# Evaluation

This folder measures search quality with `evaluate.py`. It also has `evaluate_answers.py`, which runs the conversations in `scenarios.json` through the whole workflow with the real LLM.

## Search quality

`dataset.json` has 50 questions, two for each knowledge base document, each labelled with the document that answers it. They are written the way employees talk, with a few bare error codes.

With the database running and the knowledge base loaded, run from the repo root:

```bash
python evaluation/evaluate.py
```

CI runs this on every pull request and fails if Recall@5 drops below 0.9.

### Metrics

- **Hit@1:** how often the first result is from the right document.
- **Recall@5:** how often the right document is somewhere in the top five chunks. This matters most, because the LLM will read all five.
- **MRR:** 1 divided by the position of the first right result, averaged over all questions.

### Results

Measured on GitHub Actions, 26 December 2026, with the 8-bit ONNX models:

| Method | Hit@1 | Recall@5 | MRR |
| --- | --- | --- | --- |
| Semantic only | 0.880 | 0.980 | 0.918 |
| Keyword only | 0.700 | 0.800 | 0.724 |
| Hybrid | 0.820 | 0.980 | 0.877 |
| Hybrid + reranking (used by the app) | 0.920 | 0.980 | 0.942 |

The 8-bit models round differently on different processors, so results vary slightly between runs. Another run of the same code gave semantic search 0.920, 0.980 and 0.938, and hybrid search with reranking 0.920, 1.000 and 0.946. The table shows the lower run.

Search took 12 to 16 ms per question on average, and reranking added 186 to 260 ms.

CI also runs the production image with the limits of the free server, which are 512 MB of memory and 0.1 of a processor. There it was ready after 20 seconds, used 229 MB after a few searches, and took 4 to 5 seconds per search.

### What the results show

- Keyword search is weak on full sentences, because common words such as "email" count as much as rare ones such as "5.2.2". Fusing it with semantic search lowered Hit@1 in every run.
- Reranking recovers that loss. Its lead over semantic search alone is at most two questions out of 50, which is too small to call a real improvement.
- Two changes made reranking faster without lowering the scores: 8-bit models instead of the full-size PyTorch models, which scored 0.900, 0.980 and 0.929, and reranking 10 results instead of 20.
- With one right document per question, each question is worth 0.02.

### Limits

The questions and the documents were written by the same author, and the knowledge base is small. The number of reranked results was also chosen with these questions. Expect lower numbers with real employee questions.

## Answers

`evaluate_answers.py` checks the outcome, the cited document and the team for each scenario. It does not judge the wording, so read the printed answers too. Start it from the "Answer evaluation" workflow in the Actions tab, or run it locally with `GROQ_API_KEY` set.

Runs with the real LLM, while the prompts were being improved:

| Date | Version | Passed |
| --- | --- | --- |
| 25 December 2026 | First prompts | 6 of 12 |
| 25 December 2026 | Escalate first, then steps, then questions | 14 of 17 |
| 25 December 2026 | Whole documents instead of chunks | 10 of 17 |
| 26 December 2026 | Simpler reply format for the check | 14 of 17 |
| 26 December 2026 | Second try as plain text, two clearer prompts | 17 of 17 |

Most failures in the third and fourth run had the same cause: Groq's strict JSON mode sometimes returned nothing for the check, so the draft was hidden and a human took over. The second try no longer uses that mode.

17 of 17 is one run, and the prompts were improved with these same conversations. Expect a lower rate with new ones, and some variation between runs.

Known weak spot: some steps say "follow the password reset guide", although the employee sees that guide only by opening the cited document or asking again.
