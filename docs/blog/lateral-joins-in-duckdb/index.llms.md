# Understanding lateral joins in duckdb

sql

data analysis

Author

Joram Mutenge

Published

2026-12-10

Most SQL joins combine rows from two tables based on matching values. A `LATERAL` join is different because it allows a subquery to reference values from the current row of the outer query.

When I first encountered lateral joins, I found the syntax more confusing than the concept itself. The most useful mental model is:

``` {raw}
FOR EACH ROW
    run a query
```

The query can return zero, one, or many rows, and it can use values from the outer row while it executes.

I’ll use the [clothing store sales dataset](https://github.com/jorammutenge/learn-rust/blob/main/sample_sales.csv) to answer some business questions and show where a lateral join can be useful. Let me load the data into a table called *sales*.

``` sql
CREATE TEMP TABLE sales AS (
    FROM read_csv_auto('https://raw.githubusercontent.com/jorammutenge/learn-rust/refs/heads/main/sample_sales.csv')
);
```

Finally I’ll rename some columns to remove spaces in their names.

``` sql
ALTER TABLE sales RENAME COLUMN "Account Name" TO account_name;
ALTER TABLE sales RENAME COLUMN "unit price" TO unit_price;
ALTER TABLE sales RENAME COLUMN "ext price" TO ext_price;
```

## Lateral join

A lateral join typically looks like this:

``` sql
FROM some_table t
CROSS JOIN LATERAL (
    SELECT *
    FROM another_table a
    WHERE a.id = t.id
) x
```

Notice that the subquery references `t.id` from the outer query. This means DuckDB evaluates the subquery using values from the current row produced by the outer query. Unlike many SQL constructs, I think lateral joins are easier to understand through practical examples than through syntax diagrams.

## Largest purchase per customer

A business question I can answer is: What was the largest purchase made by each customer?

A traditional aggregate query could answer part of this question.

``` sql
SELECT
    account_name,
    MAX(ext_price) AS largest_purchase
FROM sales
GROUP BY account_name;
```

    ┌───────────────────────────────┬──────────────────┐
    │         account_name          │ largest_purchase │
    │            varchar            │      double      │
    ├───────────────────────────────┼──────────────────┤
    │ Rogahn-Towne                  │           346.25 │
    │ Ernser-Dare                   │            348.3 │
    │ Schamberger, Hudson and Kuhic │           664.58 │
    │ Bashirian-Lakin               │            355.2 │
    │ Spencer-Watsica               │           1630.8 │
    │     ·                         │              ·   │
    │     ·                         │              ·   │
    │     ·                         │              ·   │
    │ Kohler Ltd                    │          1269.45 │
    │ Tillman-Schowalter            │           430.54 │
    │ Borer-Bernier                 │            888.2 │
    │ Dibbert Inc                   │           873.62 │
    │ Schultz and Sons              │           590.24 │
    └───────────────────────────────┴──────────────────┘
      718 rows (10 shown)                    2 columns

Yes, this tells me the largest purchase amount for each customer. But what if I also want to know:

- The date of the purchase
- The SKU purchased
- Any other columns from the transaction

The aggregate query no longer gives me the complete row that produced the maximum value. A lateral join allows me to retrieve the entire transaction.

``` sql
SELECT
    c.account_name,
    largest_purchase.date,
    largest_purchase.sku,
    largest_purchase.ext_price
FROM (
    SELECT DISTINCT account_name
    FROM sales
) c
CROSS JOIN LATERAL (
    SELECT
    date,
    sku,
    ext_price
    FROM sales s
    WHERE s.account_name = c.account_name
    ORDER BY ext_price DESC
    LIMIT 1
) largest_purchase
ORDER BY c.account_name;
```

    ┌───────────────────────────────┬─────────────────────┬──────────┬───────────┐
    │         account_name          │        date         │   sku    │ ext_price │
    │            varchar            │      timestamp      │ varchar  │  double   │
    ├───────────────────────────────┼─────────────────────┼──────────┼───────────┤
    │ Abbott PLC                    │ 2014-03-18 16:11:54 │ IC-59308 │    755.44 │
    │ Abbott, Rogahn and Bednar     │ 2014-02-23 12:50:34 │ ZC-07383 │     615.6 │
    │ Abshire LLC                   │ 2013-12-25 01:45:45 │ RU-25060 │    720.18 │
    │ Altenwerth, Stokes and Paucek │ 2014-06-25 07:38:43 │ RU-25060 │    843.31 │
    │ Ankunding-McCullough          │ 2014-04-14 12:10:06 │ FT-50146 │     132.3 │
    │      ·                        │          ·          │    ·     │       ·   │
    │      ·                        │          ·          │    ·     │       ·   │
    │      ·                        │          ·          │    ·     │       ·   │
    │ Zboncak LLC                   │ 2013-12-26 11:09:43 │ FT-50146 │     97.92 │
    │ Ziemann, Reynolds and McClure │ 2013-12-19 20:21:33 │ IC-59308 │    665.35 │
    │ Zieme-Corkery                 │ 2014-04-24 18:46:04 │ IC-59308 │     482.9 │
    │ Zieme-Romaguera               │ 2013-11-20 13:59:21 │ QS-76400 │    260.13 │
    │ Zulauf-Will                   │ 2014-06-07 21:09:16 │ IC-59308 │    1246.8 │
    └───────────────────────────────┴─────────────────────┴──────────┴───────────┘
      718 rows (10 shown)       use .last to show entire result        4 columns

The outer query produces one row per customer. For each customer, the lateral subquery finds the transaction with the highest sales amount. Conceptually DuckDB is doing something similar to:

``` {raw}
FOR EACH CUSTOMER
    find the largest purchase
```

This is the essence of a lateral join.

## Three largest purchases per customer

Another business question I can answer is: What were each customer’s three largest purchases?

This is a natural extension of the previous example.

``` sql
SELECT
    c.account_name,
    p.date,
    p.sku,
    p.ext_price
FROM (
    SELECT DISTINCT account_name
    FROM sales
) c
CROSS JOIN LATERAL (
    SELECT
    date,
    sku,
    ext_price
    FROM sales s
    WHERE s.account_name = c.account_name
    ORDER BY ext_price DESC
    LIMIT 3
) p
ORDER BY c.account_name,
         p.ext_price DESC;
```

    ┌───────────────────────────────┬─────────────────────┬──────────┬───────────┐
    │         account_name          │        date         │   sku    │ ext_price │
    │            varchar            │      timestamp      │ varchar  │  double   │
    ├───────────────────────────────┼─────────────────────┼──────────┼───────────┤
    │ Abbott PLC                    │ 2014-03-18 16:11:54 │ IC-59308 │    755.44 │
    │ Abbott, Rogahn and Bednar     │ 2014-02-23 12:50:34 │ ZC-07383 │     615.6 │
    │ Abshire LLC                   │ 2013-12-25 01:45:45 │ RU-25060 │    720.18 │
    │ Abshire LLC                   │ 2013-10-27 09:48:10 │ GS-95639 │     90.34 │
    │ Altenwerth, Stokes and Paucek │ 2014-06-25 07:38:43 │ RU-25060 │    843.31 │
    │               ·               │          ·          │    ·     │       ·   │
    │               ·               │          ·          │    ·     │       ·   │
    │               ·               │          ·          │    ·     │       ·   │
    │ Ziemann, Reynolds and McClure │ 2013-12-19 20:21:33 │ IC-59308 │    665.35 │
    │ Zieme-Corkery                 │ 2014-04-24 18:46:04 │ IC-59308 │     482.9 │
    │ Zieme-Romaguera               │ 2013-11-20 13:59:21 │ QS-76400 │    260.13 │
    │ Zulauf-Will                   │ 2014-06-07 21:09:16 │ IC-59308 │    1246.8 │
    │ Zulauf-Will                   │ 2014-05-05 07:36:02 │ HX-24728 │     163.4 │
    └───────────────────────────────┴─────────────────────┴──────────┴───────────┘
      991 rows (10 shown)       use .last to show entire result        4 columns

In the previous example the subquery returned exactly one row because of `LIMIT 1`. Now the subquery returns multiple rows because of `LIMIT 3`. This demonstrates one of the key characteristics of lateral joins:

> A lateral subquery can return more than one row for each row of the outer query.

## Top products within each category

A business question I can answer is: Which products generated the most revenue within each category?

Before ranking products, I first need to calculate revenue for every SKU.

``` sql
WITH sku_sales AS (
    SELECT
    category,
    sku,
    SUM(ext_price) AS revenue
    FROM sales
    GROUP BY category, sku
)
SELECT
    c.category,
    p.sku,
    p.revenue
FROM (
    SELECT DISTINCT category
    FROM sku_sales
) c
CROSS JOIN LATERAL (
    SELECT
    sku,
    revenue
    FROM sku_sales s
    WHERE s.category = c.category
    ORDER BY revenue DESC
    LIMIT 2
) p
ORDER BY c.category,
         p.revenue DESC;
```

    ┌──────────┬──────────┬───────────────────┐
    │ category │   sku    │      revenue      │
    │ varchar  │ varchar  │      double       │
    ├──────────┼──────────┼───────────────────┤
    │ Hat      │ XX-25746 │ 59384.56999999999 │
    │ Hat      │ HX-24728 │ 39909.43999999999 │
    │ Socks    │ IC-59308 │ 67312.51999999999 │
    │ Socks    │ AE-95093 │ 57146.97000000001 │
    │ Sweater  │ QS-76400 │ 69386.06999999998 │
    │ Sweater  │ RU-25060 │ 62957.69999999998 │
    └──────────┴──────────┴───────────────────┘

This query answers questions such as:

- Which sweater SKU generated the most revenue?
- Which hat SKU generated the second-highest revenue?
- What are the top-performing products within each category?

Again, the mental model is:

``` text
FOR EACH CATEGORY
    return the top 2 products
```

The outer query supplies the category, while the lateral subquery performs a customized search within that category.

## Revenue contribution of a customer’s largest sale

Another business question I can answer is: What percentage of each customer’s revenue came from their single largest transaction?

This can help identify customers whose revenue depends heavily on one large purchase. First, I use a lateral join to retrieve the largest transaction for every customer. Then I compare that value to the customer’s total revenue.

``` sql
SELECT
    c.account_name,
    largest.ext_price AS largest_sale,
    totals.total_revenue,
    ROUND(largest.ext_price / totals.total_revenue * 100, 2) AS pct_of_revenue
FROM (
    SELECT DISTINCT account_name
    FROM sales
) c
CROSS JOIN LATERAL (
    SELECT ext_price
    FROM sales s
    WHERE s.account_name = c.account_name
    ORDER BY ext_price DESC
    LIMIT 1
) largest
JOIN (
    SELECT
    account_name,
    SUM(ext_price) AS total_revenue
    FROM sales
    GROUP BY 1
) totals
ON c.account_name = totals.account_name
ORDER BY pct_of_revenue DESC;
```

    ┌───────────────────────────────┬──────────────┬────────────────────┬────────────────┐
    │         account_name          │ largest_sale │   total_revenue    │ pct_of_revenue │
    │            varchar            │    double    │       double       │     double     │
    ├───────────────────────────────┼──────────────┼────────────────────┼────────────────┤
    │ O'Conner Inc                  │        313.2 │              313.2 │          100.0 │
    │ Lind-Spencer                  │       193.78 │             193.78 │          100.0 │
    │ Lowe, Hamill and Cummings     │       365.75 │             365.75 │          100.0 │
    │ Dickens-Ebert                 │        76.16 │              76.16 │          100.0 │
    │ Lesch-Lang                    │        654.1 │              654.1 │          100.0 │
    │    ·                          │          ·   │                ·   │            ·   │
    │    ·                          │          ·   │                ·   │            ·   │
    │    ·                          │          ·   │                ·   │            ·   │
    │ Lang Ltd                      │       511.92 │ 1250.6000000000001 │          40.93 │
    │ Kuvalis-Roberts               │       1344.0 │             3296.0 │          40.78 │
    │ Herman Ltd                    │       848.55 │             2091.3 │          40.58 │
    │ VonRueden, Ritchie and Reilly │       936.18 │            2541.64 │          36.83 │
    │ D'Amore PLC                   │      1200.32 │ 3529.4100000000003 │          34.01 │
    └───────────────────────────────┴──────────────┴────────────────────┴────────────────┘
      718 rows (10 shown)           use .last to show entire result            4 columns

Customers with very high percentages may generate most of their revenue from a single purchase, while customers with lower percentages typically purchase more consistently over time. This example demonstrates that a lateral join can be combined with traditional aggregates to answer more sophisticated business questions.

## What to remember

A lateral join allows a subquery to reference values from the current row of an outer query. Unlike a traditional join, the inner query can be customized for every row produced by the outer query. The subquery can return zero, one, or many rows depending on the logic being applied.

The examples in this article all followed the same pattern: `FOR EACH CUSTOMER` or `FOR EACH CATEGORY` or `FOR EACH ROW`.

Once you start recognizing business questions that begin this way, `LATERAL JOIN`s become much easier to identify. These types of joins can help find a customer’s largest transaction, retrieve the top-N rows within a group, or combine row-level lookups with aggregate calculations by providing a flexible way to express logic that would otherwise require much more complicated SQL.

Learn more in my latest book [Effective DuckDB, on Leanpub](https://leanpub.com/effective-duckdb).
