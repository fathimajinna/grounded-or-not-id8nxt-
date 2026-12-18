# Grounded or not

Checks which claims in an AI answer a reference document supports.

## Run
```
python -m unittest -v                      # 8 tests, no dependencies
python grounded.py policy.txt answer.txt   # try it
```

## How it works
Each answer is split into claims (sentences, then clauses at ", and" / ";").
Each claim is matched to the closest reference sentence by content-word overlap, then labelled:
supported, partial, unsupported, contradicted (a number or negation differs), or off_topic.
It also lists reference sentences with numbers or rules ("must", "unless", "not") that the
answer never mentions. Thresholds (0.75 / 0.5 / 0.4) were set by hand on my example cases.

## Example cases
- Supported: "You can return items within 30 days of delivery for a full refund."
- Unsupported: "Customers can bring returned items to any store location for instant store credit."
- In between: "Items can be returned within 30 days of delivery for store credit."

## Where it gets it wrong
- "Returns are always free" is labelled unsupported, not contradicted. The policy says customers
  pay return shipping, but "free" and "pay" share no words, so word overlap can't see the conflict.
- Contradiction evidence can point to the wrong sentence: "refund in 24 hours" is flagged against
  the 30-day sentence instead of the 5-business-day one.
- Paraphrases with different vocabulary look unsupported.

## What I'd change
Add an entailment (NLI) model for claims the rules mark partial or unsupported, and tune the
thresholds on a small labelled set instead of by hand.

## Process
[Write 2 honest sentences: I drafted the first version with an AI assistant, ran the tests, and
fixed failures (for example, my "unsupported" example was off-topic, and clause splitting broke
two tests). Add anything you changed or learned yourself.]

