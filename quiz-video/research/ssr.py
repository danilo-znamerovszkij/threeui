"""Semantic Similarity Rating (SSR), after Maier et al. 2025 (arXiv:2510.08338), applied to quiz research.

Free-text answers from persona-conditioned LLM respondents are embedded and compared with
5 anchor statements per Likert scale. Following the paper (Eq. 8-9):

    p(r) ∝ cos(v_resp, v_anchor_r) − min_l cos(v_resp, v_anchor_l) + ε·δ(l, r)
    p_T(r) ∝ p(r)^(1/T)

and pmfs are averaged over m = 6 independent anchor sets. Embeddings are open source
(BAAI/bge-base-en-v1.5 via fastembed; all-MiniLM-L6-v2 as a robustness check).

Two scales are used:
  KNOW   – how sure the respondent is that they know the answer (1 = no idea … 5 = certain)
  ENGAGE – how likely they are to keep watching / play along / comment (1 = scroll past … 5 = watch & comment)
"""
import numpy as np
from functools import lru_cache

KNOW = [
    ["I have absolutely no idea, I'd just be guessing.", "I'm not really sure, it's mostly a guess.",
     "I have a vague idea but I could easily be wrong.", "I'm fairly confident I know this one.",
     "I know this for certain, it's easy."],
    ["Never heard of it, total shot in the dark.", "It doesn't ring much of a bell, I'd probably get it wrong.",
     "Something rings a bell, it's fifty-fifty for me.", "I'm pretty sure of the answer.",
     "Obviously, everyone knows that."],
    ["No clue whatsoever.", "I'd struggle with this one.", "It could go either way for me.",
     "I think I've got this.", "Easy, I'm completely sure."],
    ["I'd have to pick at random, I don't know any of these.", "I'd probably get this wrong.",
     "I'd maybe get this right, maybe not.", "I'd probably get this right.", "I'd definitely get this right."],
    ["This is way beyond what I know.", "This is harder than I'd like, I'm mostly unsure.",
     "I half remember this.", "I'm reasonably sure.", "I'm certain, no hesitation."],
    ["Haven't the foggiest.", "Hmm, not really sure at all.", "I'd hesitate between two of them.",
     "I'm leaning strongly towards one answer.", "Instant answer, no doubt at all."],
]

ENGAGE = [
    ["I'd scroll straight past this.", "I might watch a second, then probably scroll.",
     "I'd maybe watch it, I don't feel strongly either way.", "I'd probably watch to the end and play along.",
     "I'd definitely watch to the end, play along and comment my score."],
    ["Not for me at all, skip.", "Meh, probably not.", "It's alright, nothing special.",
     "I like this, I'd play along.", "I love this, I'd share it with friends."],
    ["Boring, swipe.", "It doesn't really grab me.", "Kind of interesting, I guess.",
     "This is pretty engaging.", "Really engaging, I'd watch more of these."],
    ["I wouldn't stop for this.", "I'd lose interest quickly.", "I might stick around if the question is good.",
     "I'd stop and try to answer it.", "I'd stop, answer, and want the next one straight away."],
    ["This looks cheap and generic.", "It looks a bit low effort.", "It looks fine.",
     "It looks polished and appealing.", "It looks really classy, I'd follow the account."],
    ["Definitely not watching.", "Probably not watching.", "Maybe.", "Probably watching.", "Definitely watching."],
]

SCALES = {'know': KNOW, 'engage': ENGAGE}


@lru_cache(maxsize=4)
def model(name='BAAI/bge-base-en-v1.5'):
    from fastembed import TextEmbedding
    return TextEmbedding(name)


def embed(texts, name='BAAI/bge-base-en-v1.5'):
    v = np.array(list(model(name).embed(list(texts))), dtype=np.float64)
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def pmf_from_cos(cos, eps=0.0, T=1.0):
    """cos: (n, 5) cosine similarities to one anchor set -> (n, 5) pmf (paper Eq. 8-9)."""
    cmin = cos.min(axis=1, keepdims=True)
    num = cos - cmin
    if eps:
        num = num + eps * (cos == cmin)
    p = num / np.clip(num.sum(axis=1, keepdims=True), 1e-12, None)
    if T != 1.0:
        p = p ** (1.0 / T)
        p = p / p.sum(axis=1, keepdims=True)
    return p


def ssr(texts, scale='know', name='BAAI/bge-base-en-v1.5', eps=0.0, T=1.0, sets=None):
    """Return (n, 5) pmf averaged over anchor sets, plus per-set pmfs."""
    anchors = SCALES[scale] if sets is None else [SCALES[scale][i] for i in sets]
    R = embed(texts, name)
    per = []
    for A in anchors:
        E = embed(A, name)
        per.append(pmf_from_cos(R @ E.T, eps, T))
    per = np.stack(per)
    return per.mean(axis=0), per


def mean_score(p):
    return (p * np.arange(1, 6)).sum(axis=-1)


def ks_similarity(p, q):
    """1 - sup |F_p - F_q| (paper's KS similarity) for two pmfs over 1..5."""
    return 1 - np.max(np.abs(np.cumsum(p) - np.cumsum(q)))
