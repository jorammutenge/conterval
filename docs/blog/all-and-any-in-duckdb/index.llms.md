# Understanding all and any in duckdb

Compare one value against many

sql

data analysis

Author

Joram Mutenge

Published

2026-12-30

Comparing one value to another value in SQL is easy. You use an operator like `=` or `>` and move on. But some business questions require comparing one value to a whole list of values. Did this product outsell every hat in the store? Did it outsell at least one of them? That’s what `ALL` and `ANY` are for. In this article, I’ll explain how they work, and I’ll point out two situations where they can give you a surprising answer.

## The dataset

I’ll use the [clothing store sales dataset](https://github.com/jorammutenge/learn-rust/blob/main/sample_sales.csv) to answer some business questions. Let me load the data into a table called *sales*.

``` sql
CREATE TEMP TABLE sales AS (
    SELECT * EXCLUDE("Account Number")
    FROM read_csv_auto('https://raw.githubusercontent.com/jorammutenge/learn-rust/refs/heads/main/sample_sales.csv')
);
```

I’ll rename some columns to remove spaces in their names.

``` sql
ALTER TABLE sales RENAME COLUMN "Account Name" TO account_name;
ALTER TABLE sales RENAME COLUMN "unit price" TO unit_price;
ALTER TABLE sales RENAME COLUMN "ext price" TO ext_price;
```

Several of my questions are about how many units each product sold, so I’ll also create a small table called *sku_units*.

``` sql
CREATE TEMP TABLE sku_units AS (
    SELECT
        category,
        sku,
        SUM(quantity) AS units_sold
    FROM sales
    GROUP BY category, sku
);
```

Let’s display it.

``` sql
FROM sku_units
ORDER BY category, units_sold;
```

    ┌──────────┬──────────┬────────────┐
    │ category │   sku    │ units_sold │
    │ varchar  │ varchar  │   int128   │
    ├──────────┼──────────┼────────────┤
    │ Hat      │ HX-24728 │        756 │
    │ Hat      │ XX-25746 │       1133 │
    │ Socks    │ GS-95639 │        823 │
    │ Socks    │ AE-95093 │       1062 │
    │ Socks    │ IC-59308 │       1240 │
    │ Sweater  │ FT-50146 │        995 │
    │ Sweater  │ LK-02338 │       1036 │
    │ Sweater  │ ZC-07383 │       1144 │
    │ Sweater  │ RU-25060 │       1167 │
    │ Sweater  │ QS-76400 │       1209 │
    └──────────┴──────────┴────────────┘
      10 rows                3 columns

The store sells ten products, and two of them are hats. One hat sold 756 units and the other sold 1,133. Keep those two numbers in mind because I’ll compare the other products against them.

## Why a regular comparison fails

Suppose I want to find the products that outsold the hats. My first instinct is to put the hats in a subquery and use `>`. The query below fails to execute.

``` sql
SELECT *
FROM sku_units
WHERE units_sold > (
    SELECT units_sold
    FROM sku_units
    WHERE category = 'Hat'
);
```

``` {txt}
Invalid Input Error:
More than one row returned by a subquery used as an expression - scalar
subqueries can only return a single row.
```

The subquery returns two values, 756 and 1,133, and DuckDB doesn’t know which one I want to compare against. To be fair, my question wasn’t clear either. Did I mean products that outsold *at least one* hat, or products that outsold *both* hats? `ANY` and `ALL` force me to choose.

The syntax is the same for both:

``` sql
expression operator ANY (subquery)
expression operator ALL (subquery)
```

The operator can be any of the usual comparison operators: `=`, `<>`, `<`, `<=`, `>`, or `>=`.

## ANY

`ANY` is true when the comparison holds for at least one value returned by the subquery. A business question I can answer is: Which products outsold at least one hat?

``` sql
SELECT *
FROM sku_units
WHERE category <> 'Hat'
  AND units_sold > ANY (
    SELECT units_sold
    FROM sku_units
    WHERE category = 'Hat'
)
ORDER BY units_sold DESC;
```

    ┌──────────┬──────────┬────────────┐
    │ category │   sku    │ units_sold │
    │ varchar  │ varchar  │   int128   │
    ├──────────┼──────────┼────────────┤
    │ Socks    │ IC-59308 │       1240 │
    │ Sweater  │ QS-76400 │       1209 │
    │ Sweater  │ RU-25060 │       1167 │
    │ Sweater  │ ZC-07383 │       1144 │
    │ Socks    │ AE-95093 │       1062 │
    │ Sweater  │ LK-02338 │       1036 │
    │ Sweater  │ FT-50146 │        995 │
    │ Socks    │ GS-95639 │        823 │
    └──────────┴──────────┴────────────┘

All eight products that aren’t hats made the list. To qualify, a product only had to beat the weaker hat, which sold 756 units. Even the socks at the bottom, with 823 units, clear that bar.

> **TIP:**
>
> You may come across `SOME` in other people’s queries. It means exactly the same thing as `ANY`.

## ALL

`ALL` is true only when the comparison holds for every value returned by the subquery. I’ll change one word in the previous query to answer a stricter question: Which products outsold every hat?

``` sql
SELECT *
FROM sku_units
WHERE category <> 'Hat'
  AND units_sold > ALL (
    SELECT units_sold
    FROM sku_units
    WHERE category = 'Hat'
)
ORDER BY units_sold DESC;
```

    ┌──────────┬──────────┬────────────┐
    │ category │   sku    │ units_sold │
    │ varchar  │ varchar  │   int128   │
    ├──────────┼──────────┼────────────┤
    │ Socks    │ IC-59308 │       1240 │
    │ Sweater  │ QS-76400 │       1209 │
    │ Sweater  │ RU-25060 │       1167 │
    │ Sweater  │ ZC-07383 │       1144 │
    └──────────┴──────────┴────────────┘

Now only four products remain. Each one had to beat both hats, which means selling more than 1,133 units.

`ALL` also works in a `HAVING` clause. Here’s a business question your boss is likely to ask: Which category generated the most revenue?

``` sql
SELECT
    category,
    ROUND(SUM(ext_price), 2) AS revenue
FROM sales
GROUP BY category
HAVING SUM(ext_price) >= ALL (
    SELECT SUM(ext_price)
    FROM sales
    GROUP BY category
);
```

    ┌──────────┬──────────┐
    │ category │ revenue  │
    │ varchar  │  double  │
    ├──────────┼──────────┤
    │ Sweater  │ 301716.0 │
    └──────────┴──────────┘

I used `>=` instead of `>` because the subquery includes the winning category itself. No category can have more revenue than itself, so `>` would return nothing. Another benefit of this approach is that, if two categories tied for first place, both would be returned. `ORDER BY` with `LIMIT 1` would show only one of them.

> **NOTE:**
>
> Don’t confuse this `ALL` with the one in `GROUP BY ALL` or `ORDER BY ALL`. In those clauses, `ALL` is shorthand for a list of columns. It doesn’t compare anything.

## The connection to IN and NOT IN

You’ve probably used `ANY` and `ALL` without knowing it:

- `= ANY` is the same as `IN`
- `<> ALL` is the same as `NOT IN`

Let me use `= ANY` to answer this business question: What are the five most recent orders for our two best-selling products?

``` sql
SELECT
    date,
    account_name,
    sku,
    quantity
FROM sales
WHERE sku = ANY (
    SELECT sku
    FROM sku_units
    ORDER BY units_sold DESC
    LIMIT 2
)
ORDER BY date DESC
LIMIT 5;
```

    ┌─────────────────────┬─────────────────────────────────┬──────────┬──────────┐
    │        date         │          account_name           │   sku    │ quantity │
    │      timestamp      │             varchar             │ varchar  │  int64   │
    ├─────────────────────┼─────────────────────────────────┼──────────┼──────────┤
    │ 2014-09-28 16:01:29 │ Spinka, Nienow and Christiansen │ QS-76400 │       11 │
    │ 2014-09-27 08:04:37 │ Rice, Ratke and Dietrich        │ QS-76400 │       19 │
    │ 2014-09-26 00:48:56 │ O'Kon, Braun and Corkery        │ QS-76400 │        5 │
    │ 2014-09-23 18:38:34 │ Heaney-Hilll                    │ IC-59308 │        8 │
    │ 2014-09-18 00:27:43 │ Maggio Inc                      │ IC-59308 │        4 │
    └─────────────────────┴─────────────────────────────────┴──────────┴──────────┘

And here’s `<> ALL` answering another one: Which customers with at least three orders have never bought a sweater?

``` sql
SELECT
    account_name,
    COUNT(*) AS orders
FROM sales
WHERE account_name <> ALL (
    SELECT account_name
    FROM sales
    WHERE category = 'Sweater'
)
GROUP BY account_name
HAVING COUNT(*) >= 3
ORDER BY account_name;
```

    ┌───────────────────────────────┬────────┐
    │         account_name          │ orders │
    │            varchar            │ int64  │
    ├───────────────────────────────┼────────┤
    │ Nader Group                   │      3 │
    │ Price Group                   │      3 │
    │ VonRueden, Ritchie and Reilly │      3 │
    └───────────────────────────────┴────────┘

Sweaters are the store’s biggest category, so these three customers are good candidates for a sweater promotion.

In practice, I’d write `IN` and `NOT IN` for these two queries because more people recognize them. `ANY` and `ALL` earn their place when you need operators like `>` and `<`, which `IN` can’t handle.

> **WARNING:**
>
> The opposite of `= ANY` is `<> ALL`, not `<> ANY`. The condition `sku <> ANY (...)` asks whether the SKU differs from at least one value in the list. If the list has two different SKUs, that’s true for every product, so nothing gets filtered out.

## Using ALL in a correlated subquery

So far, every subquery could run on its own. `ANY` and `ALL` also work with [correlated subqueries](../../blog/subqueries-in-duckdb/index.llms.md), where the inner query refers to a column from the outer query. This lets me answer a business question like: Which customers with at least three orders spent more than \$500 on every single order?

``` sql
SELECT
    account_name,
    COUNT(*) AS orders,
    MIN(ext_price) AS smallest_order
FROM sales s1
WHERE 500 < ALL (
    SELECT s2.ext_price
    FROM sales s2
    WHERE s2.account_name = s1.account_name
)
GROUP BY account_name
HAVING COUNT(*) >= 3
ORDER BY smallest_order DESC;
```

    ┌───────────────────────────────┬────────┬────────────────┐
    │         account_name          │ orders │ smallest_order │
    │            varchar            │ int64  │     double     │
    ├───────────────────────────────┼────────┼────────────────┤
    │ Wilderman Group               │      3 │         825.12 │
    │ Hilll, Schultz and Braun      │      3 │          749.2 │
    │ VonRueden, Ritchie and Reilly │      3 │         706.72 │
    └───────────────────────────────┴────────┴────────────────┘

For each customer, the subquery collects all their order amounts, and `ALL` checks that 500 is less than every one of them. The *smallest_order* column confirms the result. Even the smallest order from each of these customers is well above \$500.

## Two surprises to watch for

### An empty subquery

What happens when the subquery returns no rows? This store doesn’t sell shoes, so let me count the orders that were larger than every shoe order.

``` sql
SELECT COUNT(*) AS orders
FROM sales
WHERE ext_price > ALL (
    SELECT ext_price
    FROM sales
    WHERE category = 'Shoes'
);
```

    ┌────────┐
    │ orders │
    │ int64  │
    ├────────┤
    │   1000 │
    └────────┘

I got all 1,000 orders. That looks wrong, but it’s logical. There isn’t a single shoe order that breaks the condition, so `ALL` is true. `ANY` does the reverse. With no rows, there’s nothing to match, so it’s false and the count would be zero.

This matters because a misspelled category name won’t raise an error. It will quietly return every row in your table.

### Null values

The second surprise is null values. I’ll compare the number 5 with a short list to show what happens. In DuckDB, `ANY` and `ALL` accept a list as well as a subquery.

``` sql
SELECT
    5 > ALL ([1, 2]) AS all_without_null,
    5 > ALL ([1, 2, NULL]) AS all_with_null,
    5 > ANY ([1, 2, NULL]) AS any_with_null;
```

    ┌──────────────────┬───────────────┬───────────────┐
    │ all_without_null │ all_with_null │ any_with_null │
    │     boolean      │    boolean    │    boolean    │
    ├──────────────────┼───────────────┼───────────────┤
    │ true             │ NULL          │ true          │
    └──────────────────┴───────────────┴───────────────┘

The number 5 is greater than 1 and 2, but DuckDB can’t tell whether it’s greater than an unknown value. It therefore can’t confirm that the comparison holds for *every* value, and `ALL` returns NULL. In a `WHERE` clause, NULL is treated like false, so the row disappears. `ANY` isn’t affected here because it only needs one match, and it already found one.

The fix is to add `WHERE column IS NOT NULL` inside the subquery.

## What about MIN and MAX?

You may have noticed that beating every hat is the same as beating the best-selling hat. That’s why many of these comparisons can be rewritten with `MIN` or `MAX`:

| Condition     | Similar to             |
|:--------------|:-----------------------|
| `> ALL (...)` | greater than the `MAX` |
| `> ANY (...)` | greater than the `MIN` |
| `< ALL (...)` | less than the `MIN`    |
| `< ANY (...)` | less than the `MAX`    |

I say “similar” because they differ in the two situations I just covered. `MIN` and `MAX` ignore null values, and they return NULL when there are no rows. For example, replacing `> ALL` with `MAX` in the shoes query would give a count of zero instead of 1,000.

Use whichever version makes the business question easier to read.

## What to remember

`ANY` and `ALL` let you compare one value against many. `ANY` needs the comparison to be true for at least one value, while `ALL` needs it to be true for every value.

When you’re unsure which one to use, say the business question out loud. If it contains “at least one”, you want `ANY`. If it contains “every”, you want `ALL`. And before you trust the result of an `ALL` query, check that the subquery returns rows and that none of them are null.

Learn more ways to answer business questions with SQL in my book [Effective DuckDB, on Leanpub](https://leanpub.com/effective-duckdb).
