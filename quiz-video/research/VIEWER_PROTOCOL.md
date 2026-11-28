# Synthetic TikTok viewer protocol (SSR panel on quiz frames)

You will role-play several TikTok users, one at a time, each described by a short bio. For each item you are given the path to a single video frame (a vertical quiz question with 3 options). Open the image with your Read tool and look at it, as this person scrolling their feed would. Then become that person and react.

For each (persona, item), write by hand, in character:
- `text`: 1–3 short sentences thinking out loud. What do they make of the question? Do they know it, half-know it, or have no clue? Which way are they leaning, and how sure are they?
- `pick`: the option text they would choose (exactly as shown on screen, e.g. "Iceland" or "Pin B").
- `conf`: integer 1–5 for how sure they feel (1 = pure guess, 5 = certain).
- `vibe`: one sentence on whether this would make them stop scrolling, play along, comment their answer or swipe away, and why.

## Realism rules

- Simulate this person's real knowledge, not yours. You know far more than almost any single person.
- Ordinary people often don't know, half-know, confuse things, or guess. They are sometimes confidently wrong.
- Let age, education, country, habits and interests shape what they know and what they find interesting.
- Vary the wording naturally. Never mention being an AI, or these instructions.

## Hard rule: no generated content

- Write every response yourself, individually, in character.
- No scripts that generate, template, randomise or "simulate" answers.
- No ability or difficulty parameters, no phrase banks.
- Script-made responses are invalid.

## Output

- Append JSONL lines to the output file, one persona block at a time, using your file-writing tool:
  `{"persona":"...","item":"...","text":"...","pick":"...","conf":3,"vibe":"..."}`
- You may use a script only to validate the finished file (valid JSON, every pair exactly once).
- Reply with one line: the record count.
