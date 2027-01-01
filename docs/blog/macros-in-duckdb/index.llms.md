# Macros in duckdb

Write a query once and reuse it by name

sql

data analysis

Author

Joram Mutenge

Published

2026-12-31

Some business questions come back every week with one small change. Who are our top customers for hats? What about sweaters? You could copy the old query and edit the category, but soon you’ll have ten versions of the same query to maintain. A macro lets you save the query under a name and pass in the part that changes. In this article, I’ll explain the two types of macros in DuckDB, and I’ll point out a naming mistake that can give you a wrong answer without raising an error.

## Think of stored procedures

If you’ve used a database like SQL Server, you’ve probably met stored procedures. You save some SQL in the database, give it a name, and run it whenever you need it. Here’s what one looks like in SQL Server:

``` sql
CREATE PROCEDURE top_customers @cat VARCHAR(20)
AS
SELECT TOP 5 account_name, SUM(ext_price) AS revenue
FROM sales
WHERE category = @cat
GROUP BY account_name
ORDER BY revenue DESC;

EXEC top_customers @cat = 'Hat';
```

At present, DuckDB doesn’t have stored procedures. Macros are the closest thing to them. They also have a name, accept parameters, and keep your logic in one place. They can’t do everything a stored procedure can, and I’ll cover the differences later in the article.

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

Let’s display the data.

``` sql
FROM sales;
```

    ┌────────────────────────────┬──────────┬──────────┬──────────┬────────────┬───────────┬─────────────────────┐
    │        account_name        │   sku    │ category │ quantity │ unit_price │ ext_price │        date         │
    │          varchar           │ varchar  │ varchar  │  int64   │   double   │  double   │      timestamp      │
    ├────────────────────────────┼──────────┼──────────┼──────────┼────────────┼───────────┼─────────────────────┤
    │ Fritsch-Glover             │ HX-24728 │ Hat      │        1 │      98.98 │     98.98 │ 2014-09-28 11:56:02 │
    │ O'Conner Inc               │ LK-02338 │ Sweater  │        9 │       34.8 │     313.2 │ 2014-04-24 16:51:22 │
    │ Beatty and Sons            │ ZC-07383 │ Sweater  │       12 │      60.24 │    722.88 │ 2014-09-17 17:26:22 │
    │ Gleason, Bogisich and Fra… │ QS-76400 │ Sweater  │        5 │      15.25 │     76.25 │ 2014-01-30 07:34:02 │
    │ Morissette-Heathcote       │ RU-25060 │ Sweater  │       19 │      51.83 │    984.77 │ 2014-08-24 06:18:12 │
    │        ·                   │    ·     │    ·     │        · │        ·   │       ·   │          ·          │
    │        ·                   │    ·     │    ·     │        · │        ·   │       ·   │          ·          │
    │        ·                   │    ·     │    ·     │        · │        ·   │       ·   │          ·          │
    │ Brekke and Sons            │ FT-50146 │ Sweater  │        2 │      46.48 │     92.96 │ 2014-08-10 16:20:32 │
    │ Lang-Wunsch                │ IC-59308 │ Socks    │       19 │      29.25 │    555.75 │ 2013-11-20 13:32:45 │
    │ Bogisich and Sons          │ IC-59308 │ Socks    │       18 │      54.79 │    986.22 │ 2014-03-10 08:11:59 │
    │ Kutch, Cormier and Harber  │ RU-25060 │ Sweater  │       15 │      62.53 │    937.95 │ 2014-04-11 02:50:03 │
    │ Roberts, Volkman and Batz  │ LK-02338 │ Sweater  │       11 │       86.4 │     950.4 │ 2014-02-14 20:10:42 │
    └────────────────────────────┴──────────┴──────────┴──────────┴────────────┴───────────┴─────────────────────┘
      1000 rows (10 shown)                       use .last to show entire result                       7 columns

## Scalar macros

A scalar macro returns a single value, so you use it the same way you’d use a built-in function like `ROUND`. The syntax is:

``` sql
CREATE MACRO macro_name(parameter1, parameter2) AS expression;
```

Percentages are a good first example because the formula is short, but it’s easy to mistype. I’ll create a macro called *pct_of*.

``` sql
CREATE MACRO pct_of(part, whole) AS
    ROUND(100 * part / whole, 2);
```

Notice that I didn’t specify data types for the parameters. DuckDB works them out when I use the macro.

Now I can answer the business question: What percentage of total revenue does each category bring in?

``` sql
SELECT
    category,
    ROUND(SUM(ext_price), 2) AS revenue,
    pct_of(
        SUM(ext_price),
        (SELECT SUM(ext_price) FROM sales)
    ) AS pct_of_revenue
FROM sales
GROUP BY category
ORDER BY revenue DESC;
```

    ┌──────────┬───────────┬────────────────┐
    │ category │  revenue  │ pct_of_revenue │
    │ varchar  │  double   │     double     │
    ├──────────┼───────────┼────────────────┤
    │ Sweater  │  301716.0 │          52.92 │
    │ Socks    │ 169169.93 │          29.67 │
    │ Hat      │  99294.01 │          17.41 │
    └──────────┴───────────┴────────────────┘

Sweaters bring in more than half of the revenue. The query is also easier to read because the name *pct_of* tells you what’s being calculated.

### Keeping business rules in one place

Macros are also useful for definitions that people in a company need to agree on. Suppose the store calls an order *Large* if it’s worth at least \$1,000, and *Medium* if it’s worth at least \$500.

``` sql
CREATE MACRO order_size(amount) AS
    CASE
        WHEN amount >= 1000 THEN 'Large'
        WHEN amount >= 500 THEN 'Medium'
        ELSE 'Small'
    END;
```

A business question I can answer is: How much revenue comes from each order size?

``` sql
SELECT
    order_size(ext_price) AS size,
    COUNT(*) AS orders,
    ROUND(SUM(ext_price), 2) AS revenue
FROM sales
GROUP BY size
ORDER BY revenue DESC;
```

    ┌─────────┬────────┬───────────┐
    │  size   │ orders │  revenue  │
    │ varchar │ int64  │  double   │
    ├─────────┼────────┼───────────┤
    │ Large   │    184 │ 243027.37 │
    │ Medium  │    282 │ 201766.94 │
    │ Small   │    534 │ 125385.63 │
    └─────────┴────────┴───────────┘

Only 184 of the 1,000 orders are large, yet they bring in the most revenue. If the store later decides that a large order starts at \$1,200, I only have to change the macro. Every query that uses it will pick up the new rule.

### Default values

You can give a parameter a default value with `:=`. The macro below calculates a discounted price, and the discount is 10% unless I say otherwise.

``` sql
CREATE MACRO discounted(amount, pct := 10) AS
    ROUND(amount * (1 - pct / 100), 2);
```

Let me answer this business question: What would our five biggest orders be worth after a 10% discount, and after a 25% discount?

``` sql
SELECT
    sku,
    ext_price,
    discounted(ext_price) AS ten_pct_off,
    discounted(ext_price, pct := 25) AS twenty_five_pct_off
FROM sales
ORDER BY ext_price DESC
LIMIT 5;
```

    ┌──────────┬───────────┬─────────────┬─────────────────────┐
    │   sku    │ ext_price │ ten_pct_off │ twenty_five_pct_off │
    │ varchar  │  double   │   double    │       double        │
    ├──────────┼───────────┼─────────────┼─────────────────────┤
    │ AE-95093 │    1958.6 │     1762.74 │             1468.95 │
    │ QS-76400 │    1938.6 │     1744.74 │             1453.95 │
    │ IC-59308 │    1927.4 │     1734.66 │             1445.55 │
    │ GS-95639 │   1897.53 │     1707.78 │             1423.15 │
    │ ZC-07383 │    1880.8 │     1692.72 │              1410.6 │
    └──────────┴───────────┴─────────────┴─────────────────────┘

I could have written `discounted(ext_price, 25)` and gotten the same result. I prefer to include the parameter name because it tells the reader what 25 means.

## Table macros

A table macro returns a whole table instead of a single value. This is the type that feels most like a stored procedure. The only change in the syntax is the word `TABLE` after `AS`:

``` sql
CREATE MACRO macro_name(parameter1, parameter2) AS TABLE
    SELECT ...;
```

Here’s the DuckDB version of the SQL Server procedure I showed you earlier. I’ve added a second parameter, *n*, to control how many customers are returned.

``` sql
CREATE MACRO top_customers(cat, n := 5) AS TABLE
    SELECT
        account_name,
        COUNT(*) AS orders,
        ROUND(SUM(ext_price), 2) AS revenue
    FROM sales
    WHERE category = cat
    GROUP BY account_name
    ORDER BY revenue DESC
    LIMIT n;
```

Because it returns a table, I use it in the `FROM` clause. First question: Who are our top five customers for hats?

``` sql
FROM top_customers('Hat');
```

    ┌────────────────────────────┬────────┬─────────┐
    │        account_name        │ orders │ revenue │
    │          varchar           │ int64  │ double  │
    ├────────────────────────────┼────────┼─────────┤
    │ Legros-Larson              │      2 │ 2743.07 │
    │ Wilderman Group            │      1 │  1749.0 │
    │ Douglas, Monahan and Beier │      1 │ 1595.81 │
    │ Kilback-Hettinger          │      1 │ 1575.36 │
    │ Treutel, Muller and O'Kon  │      1 │ 1513.34 │
    └────────────────────────────┴────────┴─────────┘

And who are our top three customers for sweaters?

``` sql
FROM top_customers('Sweater', n := 3);
```

    ┌────────────────────────────────┬────────┬─────────┐
    │          account_name          │ orders │ revenue │
    │            varchar             │ int64  │ double  │
    ├────────────────────────────────┼────────┼─────────┤
    │ Hilll, Schultz and Braun       │      3 │ 3390.29 │
    │ McLaughlin, McKenzie and Kulas │      2 │ 2478.46 │
    │ Jacobs-Howell                  │      2 │ 2441.76 │
    └────────────────────────────────┴────────┴─────────┘

That’s two business questions answered with one line each.

If you miss typing `EXEC` in SQL Server, DuckDB has a `CALL` statement that also runs a table macro. I’ll use it with a macro that reports sales between two dates.

``` sql
CREATE MACRO sales_report(start_date, end_date) AS TABLE
    SELECT
        category,
        COUNT(*) AS orders,
        SUM(quantity) AS units_sold,
        ROUND(SUM(ext_price), 2) AS revenue
    FROM sales
    WHERE CAST(date AS DATE) BETWEEN start_date AND end_date
    GROUP BY category
    ORDER BY revenue DESC;
```

Now I can ask: How did each category perform in the first quarter of 2014?

``` sql
CALL sales_report('2014-01-01', '2014-03-31');
```

    ┌──────────┬────────┬────────────┬──────────┐
    │ category │ orders │ units_sold │ revenue  │
    │ varchar  │ int64  │   int128   │  double  │
    ├──────────┼────────┼────────────┼──────────┤
    │ Sweater  │    127 │       1348 │ 73714.23 │
    │ Socks    │     79 │        859 │  43860.6 │
    │ Hat      │     30 │        352 │ 16265.49 │
    └──────────┴────────┴────────────┴──────────┘

For any other period, I only need to change the two dates.

## How macros differ from stored procedures

Macros and stored procedures solve the same problem of reusing SQL, but they aren’t the same thing. Here’s how they compare:

|  | Stored procedure in SQL Server | Macro in DuckDB |
|:---|:---|:---|
| Has a name and parameters | Yes | Yes |
| Can have default values | Yes | Yes |
| Can run several statements | Yes | No, only one expression or query |
| Can insert, update, or delete rows | Yes | No |
| Can use variables, `IF` blocks, and loops | Yes | No |
| Can be used inside a `SELECT` query | No | Yes |

Let me show you two of those differences.

### A macro can’t change your data

Suppose I want a macro that removes all the orders for a product. The query below fails to execute.

``` sql
CREATE MACRO remove_product(product) AS TABLE
    DELETE FROM sales
    WHERE sku = product;
```

``` {txt}
Parser Error:
syntax error at or near "DELETE"

LINE 2:     DELETE FROM sales
            ^^^^^^
```

A macro can only read data. If you need to run several steps that change your tables, put them in a SQL script or call DuckDB from a language like Python.

### A macro can be part of a bigger query

This is where macros have the advantage. In SQL Server, you can’t put a stored procedure in a `FROM` clause. A table macro belongs there, which means you can filter it, sort it, or join it to something else.

Here’s a business question that takes advantage of this: Who is the top customer in each category?

``` sql
SELECT
    c.category,
    t.account_name,
    t.revenue
FROM (SELECT DISTINCT category FROM sales) c,
    top_customers(c.category, n := 1) t
ORDER BY t.revenue DESC;
```

    ┌──────────┬───────────────────────────────┬─────────┐
    │ category │         account_name          │ revenue │
    │ varchar  │            varchar            │ double  │
    ├──────────┼───────────────────────────────┼─────────┤
    │ Sweater  │ Hilll, Schultz and Braun      │ 3390.29 │
    │ Hat      │ Legros-Larson                 │ 2743.07 │
    │ Socks    │ VonRueden, Ritchie and Reilly │ 2541.64 │
    └──────────┴───────────────────────────────┴─────────┘

DuckDB ran *top_customers* for each category and combined the results. This is a [lateral join](../../blog/lateral-joins-in-duckdb/index.llms.md), and the macro hides most of the complexity.

> **NOTE:**
>
> SQL Server users may notice that this behavior is closer to an *inline table-valued function* than a stored procedure. That’s true. I compare macros to stored procedures because that’s what most people reach for when they want to save a query and reuse it.

## Watch your parameter names

You may have wondered why I named the parameter *cat* instead of *category*. Here’s what happens when a parameter has the same name as a column. This macro should count the orders in a category.

``` sql
CREATE MACRO count_orders(category) AS TABLE
    SELECT COUNT(*) AS orders
    FROM sales
    WHERE category = category;
```

How many hat orders do we have?

``` sql
FROM count_orders('Hat');
```

    ┌────────┐
    │ orders │
    │ int64  │
    ├────────┤
    │   1000 │
    └────────┘

I got 1,000, which is every order in the table. DuckDB replaced both sides of the condition with my parameter, so the filter became `'Hat' = 'Hat'`. That’s always true, so nothing was filtered out.

The fix is to give the parameter a different name. I’ll use `CREATE OR REPLACE` because the macro already exists.

``` sql
CREATE OR REPLACE MACRO count_orders(cat) AS TABLE
    SELECT COUNT(*) AS orders
    FROM sales
    WHERE category = cat;
```

``` sql
FROM count_orders('Hat');
```

    ┌────────┐
    │ orders │
    │ int64  │
    ├────────┤
    │    177 │
    └────────┘

Now I get the correct answer, 177 orders.

> **WARNING:**
>
> DuckDB won’t warn you about this mistake. Before you trust a new macro, compare its result with a regular query.

## Managing your macros

After a while, you may forget which macros you’ve created. DuckDB keeps track of them, and you can list them with `duckdb_functions()`.

``` sql
SELECT
    function_name,
    function_type,
    parameters
FROM duckdb_functions()
WHERE function_type IN ('macro', 'table_macro')
  AND NOT internal
ORDER BY function_type, function_name;
```

    ┌───────────────┬───────────────┬────────────────────────┐
    │ function_name │ function_type │       parameters       │
    │    varchar    │    varchar    │       varchar[]        │
    ├───────────────┼───────────────┼────────────────────────┤
    │ discounted    │ macro         │ [amount, pct]          │
    │ order_size    │ macro         │ [amount]               │
    │ pct_of        │ macro         │ [part, whole]          │
    │ count_orders  │ table_macro   │ [cat]                  │
    │ sales_report  │ table_macro   │ [start_date, end_date] │
    │ top_customers │ table_macro   │ [cat, n]               │
    └───────────────┴───────────────┴────────────────────────┘

The `NOT internal` condition hides the macros that come with DuckDB. If you also want to see the SQL behind each macro, add the *macro_definition* column.

To delete a macro you no longer need, use `DROP MACRO`.

``` sql
DROP MACRO count_orders;
```

> **TIP:**
>
> If you’re connected to a database file, your macros are saved in it and will be there the next time you open it. If you only need a macro for the current session, use `CREATE TEMP MACRO`.

## What to remember

A macro is a saved piece of SQL with a name and parameters. Use a scalar macro when you want a single value, such as a percentage or a label. Use a table macro when you want a whole result set, such as a report.

Since DuckDB doesn’t have stored procedures at present, macros are the natural choice for SQL you run again and again. Just remember that they can only read data, not change it. And never give a parameter the same name as a column.

Learn more ways to answer business questions with SQL in my book [Effective DuckDB, on Leanpub](https://leanpub.com/effective-duckdb).
