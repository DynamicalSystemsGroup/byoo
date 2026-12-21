# Spike outcome (fixture)

## 1. Question

Does the practice record a confirmation?

## 2. Method

A search of the whole checkout.

## 3. Evidence

The flag is read at `ant:src/cli.py:10-12`.

## 4. Finding

**No confirmation record exists.** The confirmation is a typed yes.

## 5. Implication for the contracts

A signature is optional.

## 6. Routing

Open points pass to a later package.
