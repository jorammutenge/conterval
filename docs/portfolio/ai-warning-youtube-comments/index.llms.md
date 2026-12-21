# An AI extinction warning, 20,000 comments later: what did viewers actually hear?

Data analysis

Text analysis

Polars text analysis of 20,000 YouTube comments on an AI-risk podcast. The most-liked reaction wasn’t fear of superintelligence. It was wanting the internet switched off.

Published

December 2026

Data: 13,697 comments and 6,487 replies, collected 20 Dec 2026 Tools: Python, Polars, hvPlot, great_tables, Quarto

Show the Polars code

``` python
import polars as pl
import holoviews as hv
import hvplot.polars  # noqa: F401  (adds .hvplot to polars frames)
from bokeh.models import NumeralTickFormatter
from great_tables import GT, loc, style

hv.extension("bokeh")

# Brand colors. Cobalt carries the story, gray is context, orange marks the exception.
COBALT, NAVY, MIST, GRAY, ORANGE = "#1919e6", "#191970", "#8181fe", "#a3a3bd", "#eb6834"
PCT = NumeralTickFormatter(format="0%")
PCT1 = NumeralTickFormatter(format="0.0%")


def finish(plot, **kw):
    """Shared chart chrome: no toolbar, quiet grid, one type scale."""
    opts = dict(
        toolbar=None, show_grid=True,
        fontsize={"labels": "10pt", "ticks": "9pt", "legend": "9pt", "title": "11pt"},
        gridstyle={"grid_line_color": "#e6e6f5"},
    )
    return plot.opts(**(opts | kw))


def dumbbell(df, label, height, fmt=PCT):
    """Gray dot: share of comments. Blue dot: share of likes. One row per tag."""
    df = df.select(
        pl.col("tag").alias(label), "n",
        pl.col("share_comments").alias("Share of comments"),
        pl.col("share_likes").alias("Share of likes"),
    ).reverse()
    seg = hv.Segments(df, kdims=["Share of comments", label, "Share of likes", label]).opts(color=GRAY, line_width=2)
    said = hv.Scatter(df, kdims=["Share of comments"], vdims=[label, "n"]).opts(color=GRAY, size=11, tools=["hover"])
    liked = hv.Scatter(df, kdims=["Share of likes"], vdims=[label, "n"]).opts(color=COBALT, size=11, tools=["hover"])
    return finish(
        (seg * said * liked).opts(hv.opts.Scatter(xformatter=fmt), hv.opts.Segments(xformatter=fmt)),
        height=height, responsive=True, ylabel="",
        xlabel="Share of comments (gray) → share of likes (blue)",
    ).redim.values(**{label: df[label].to_list()})


def pct(x, digits=0):
    return f"{x:.{digits}%}"


def table(df):
    """A great_tables table in the site's house style."""
    return (
        GT(df)
        .tab_options(table_font_size="14px", column_labels_font_weight="600",
                     table_border_top_style="hidden", table_width="100%")
        .tab_style(style.text(color=NAVY), loc.column_labels())
    )
```

## The challenge

In December 2026, *The Diary of a CEO* published a two-hour interview with Nate Soares, president of the Machine Intelligence Research Institute: *“He Turned Down \$200 Million To Warn You: They Hid The 60-Page AI Report!”* His argument is that building superintelligent AI is likely to end humanity, and that governments should stop it by international agreement. One timeline from the episode, “6 to 18 months”, spread quickly.

# An error occurred.

Unable to execute JavaScript.

Within two weeks the video had 13,697 top-level comments and 6,487 replies. Someone whose job is to communicate a message, such as an AI-safety campaigner or the show’s producers, would want to know whether it landed. Watching the video can’t tell them that. The comment section can.

I worked through five questions:

1.  **Who actually gets heard?** Is a comment section a crowd, or a handful of voices?
2.  **What do viewers talk about, and what does the crowd reward?**
3.  **Did the warning push people to act, or to give up?**
4.  **Is the reply section a debate or a pile-on?**
5.  **How far into a two-hour episode did people get?**

## The approach

- **Separate what is said from what is rewarded.** Every theme is measured twice: its share of comments (who is talking) and its share of likes (what the audience endorses). I also report a hit rate, the share of a theme’s comments that reach 10+ likes. One viral comment can swing the share of likes, but it can’t swing the hit rate.
- **Tag text with readable rules, not a black box.** Each theme is a regular expression applied with Polars’ `str.contains`. A comment can carry several themes. I read random matches for every tag and tightened the patterns until they stayed on topic. Anyone can check or change them.
- **Show uncertainty.** Hit rates come with 95% Wilson intervals, calculated in Polars expressions, so small themes don’t look more certain than they are.
- **Know the data’s limits.** YouTube rounds like counts above 1,000 (“15K”). Comment times are relative labels (“2 weeks ago”), so the timing is only accurate to the day. The tags are written in English, and about 6% of comments use non-Latin scripts. The channel’s own pinned comment is left out of every like statistic.

Show the Polars code

``` python
comments_raw = pl.read_parquet("../../datasets/doac_ai_comments.parquet")
replies = pl.read_parquet("../../datasets/doac_ai_replies.parquet")

# The channel's pinned "hit the like button" comment isn't a viewer reaction.
comments = comments_raw.filter(~pl.col("author_is_uploader"))

# "2 weeks ago" covers everything 14+ days old at collection: the launch window.
comments = comments.with_columns(
    launch_window=pl.col("_time_text").str.starts_with("2 weeks"),
    text_lc=pl.col("text").str.to_lowercase(),
)

n_comments, n_replies = comments.height, replies.height
n_people = pl.concat([comments.select("author_id"), replies.select("author_id")]).n_unique()
```

## 1. Who actually gets heard?

Show the Polars code

``` python
ranked = comments.sort("like_count", descending=True).with_columns(
    cum_like_share=pl.col("like_count").cum_sum() / pl.col("like_count").sum(),
    rank_share=(pl.int_range(pl.len()) + 1) / pl.len(),
)
top1_share = ranked.filter(pl.col("rank_share") <= 0.01)["cum_like_share"].max()
zero_share = comments.select((pl.col("like_count") == 0).mean()).item()
replied_share = comments.select(pl.col("id").is_in(replies["thread_id"].implode()).mean()).item()

window = comments.group_by("launch_window").agg(
    n=pl.len(), mean_likes=pl.col("like_count").mean()
)
early = window.filter(pl.col("launch_window")).row(0, named=True)
late = window.filter(~pl.col("launch_window")).row(0, named=True)
```

The video drew 13,696 comments and 6,487 replies from 14,295 different accounts. The applause went to very few of them. **84% of comments got no likes at all, and the top 1% of comments collected 93% of every like given.** Only 6% of comments got even one reply.

Show the Polars code

``` python
band = (
    pl.when(pl.col("like_count") == 0).then(pl.lit("0 likes"))
    .when(pl.col("like_count") < 10).then(pl.lit("1–9"))
    .when(pl.col("like_count") < 100).then(pl.lit("10–99"))
    .when(pl.col("like_count") < 1000).then(pl.lit("100–999"))
    .otherwise(pl.lit("1,000+"))
)
order = ["0 likes", "1–9", "10–99", "100–999", "1,000+"]

bands = (
    comments.group_by(band.alias("Likes on the comment"))
    .agg(comments=pl.len(), likes=pl.col("like_count").sum())
    .with_columns(
        (pl.col(c) / pl.col(c).sum()).alias(name)
        for c, name in [("comments", "Share of comments"), ("likes", "Share of all likes")]
    )
    .sort(pl.col("Likes on the comment").replace_strict(order, list(range(5))))
)

shares = bands.unpivot(
    index="Likes on the comment", on=["Share of comments", "Share of all likes"],
    variable_name="measure", value_name="share",
).with_columns(pl.col("measure").replace({"Share of comments": "All comments", "Share of all likes": "All likes"}))

finish(
    shares.hvplot.barh(
        x="measure", y="share", by="Likes on the comment", stacked=True,
        color=["#d9d9e6", GRAY, MIST, COBALT, NAVY], responsive=True, height=200,
        xformatter=PCT, legend="right", bar_width=0.6,
    ),
    xlabel="", ylabel="",
)
```

Each bar adds up to 100%. Most comments sit in the lightest segment, with no likes at all. Most likes sit in the darkest, a handful of comments with 1,000+ likes each.

Arriving late made a comment close to invisible. Comments from the launch window averaged 6.7 likes. The 3,304 posted after that averaged 0.8.

**What this means:** a comment section is a few hundred comments the crowd chooses to amplify, plus a long tail almost no one reads. Counting comments shows what people say. Counting likes shows what the audience agrees with. The rest of the analysis tracks both.

## 2. What do viewers talk about, and what does the crowd reward?

Show the Polars code

``` python
THEMES = {
    "Unplug & go back to the 90s": r"(go(ing)? back to (the )?(80s|90s|old|simpler|a world)|\b(80s|90s|nineties|eighties)\b|landlines?|blockbuster|before (the )?(internet|smart ?phones|social media|tech)|without (the )?(internet|phones|smart ?phones|social media)|(turn|shut|switch)(ed)? off the internet|internet (to )?(get )?turned off|\boffline\b|unplug\w*|childhood|good old days|simpler times|step off the internet|life before)",
    "Gallows humour": r"(\b18 months\b|😂|🤣|\blol\b|\blmao\b|\bhaha\w*|plot twist|dishwasher)",
    "Pop-culture parallels": r"\b(terminator|skynet|jurassic|matrix|don'?t look up|wargames|war games|ex machina|movies?|black mirror|oppenheimer|hal 9000|sci.?fi)\b",
    "The people building it": r"\b(elites?|billionaires?|ceos?|the rich|rich (people|men|guys)|greed\w*|bunkers?|altman|musk|zuckerberg|thiel|bezos|tech bros?|oligarch\w*|(few|\d+|handful of|small group of) (people|men|dudes|guys|individuals)|(people|those|men) (behind|who (develop|build|control|decide|run|make))\w*|psychopath\w*|narcissist\w*|sociopath\w*)\b",
    "Fear & extinction": r"\b(extinct\w*|doomed|kill us|wipe us|end of humanity|end of the world|terrif\w*|scared|scary|frighten\w*|anxi\w*|horrif\w*|apocalyp\w*)\b",
    "Data centres & resources": r"\b(data ?cent(er|re)s?|electricity|water|energy|power grid)\b",
    "Faith & religion": r"\b(god|jesus|christ|bible|pray\w*|lord|scriptures?|revelations?|antichrist|biblical|prophec\w*|satan\w*|demons?|holy spirit|repent\w*)\b",
    "Jobs & the economy": r"\b(jobs?|unemploy\w*|economy|economic|ubi|universal basic|workers?|careers?|income)\b",
    "Praise for the episode": r"\b(thank you|great (episode|conversation|interview|podcast|guest|discussion)|brilliant|excellent|important (conversation|episode|interview|discussion)|well done|eye.?opening|must watch|best episode)\b",
}

STANCES = {
    "Resigned": r"(too late|doomed|we.?re (all )?(cooked|done|screwed|finished)|it.?s over|nothing (we|i|anyone) can do|can.?t (do|stop) (anything|it)|enjoy (what|the time|your|life)|live my life|inevitable|no hope|hopeless|game over|is cooked)",
    "Calls to act": r"(regulat\w*|\bban (it|ai|this|them)\b|\bpause\b|treaty|treaties|protest\w*|petition|contact (your|my)|write to (your|my)|call your|email your|representatives?|\bmps?\b|senators?|congress\w*|legislat\w*|shut (it |them |this )?(all )?down|stop (building|developing|the race|this race)|grassroots|pauseai)",
    "Skeptical": r"\b(hype\w*|fear ?monger\w*|doomers?|grift\w*|bubble|nonsense|overblown|exaggerat\w*|cure (for )?cancer|just a tool|autocomplete|clickbait|propaganda|scare tactics?|sell(ing)? (his |a |the )?books?|alarmis\w*|not (going to|gonna) happen)\b",
}

tagged = comments.with_columns(
    pl.col("text_lc").str.contains(pattern).alias(name)
    for name, pattern in (THEMES | STANCES).items()
)
```

Show the Polars code

``` python
def wilson(k, n, z=1.96):
    """95% Wilson interval for a proportion, written as Polars expressions."""
    p = k / n
    centre = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    half = z * (p * (1 - p) / n + z**2 / (4 * n**2)).sqrt() / (1 + z**2 / n)
    return (centre - half).alias("low"), (centre + half).alias("high")


total_likes = comments["like_count"].sum()
top_comment_id = ranked["id"][0]
total_likes_ex_top = total_likes - ranked["like_count"][0]
base_hit = comments.select((pl.col("like_count") >= 10).mean()).item()


def summarise(groups):
    """One row per tag: volume, share of likes, and hit rate with its interval."""
    return (
        tagged.unpivot(index=["id", "like_count"], on=list(groups), variable_name="tag", value_name="match")
        .filter("match")
        .group_by("tag")
        .agg(
            n=pl.len(),
            likes=pl.col("like_count").sum(),
            likes_ex_top=pl.col("like_count").filter(pl.col("id") != top_comment_id).sum(),
            hits=(pl.col("like_count") >= 10).sum(),
        )
        .with_columns(
            share_comments=pl.col("n") / n_comments,
            share_likes=pl.col("likes") / total_likes,
            share_likes_ex_top=pl.col("likes_ex_top") / total_likes_ex_top,
            hit_rate=pl.col("hits") / pl.col("n"),
        )
        .with_columns(*wilson(pl.col("hits"), pl.col("n")))
        .with_columns(lift=pl.col("share_likes") / pl.col("share_comments"))
        .sort("share_likes", descending=True)
    )


themes = summarise(THEMES)
t = {r["tag"]: r for r in themes.iter_rows(named=True)}
unplug = t["Unplug & go back to the 90s"]
builders = t["The people building it"]
humour = t["Gallows humour"]
faith = t["Faith & religion"]
praise = t["Praise for the episode"]
untagged = tagged.select(~pl.any_horizontal(list(THEMES))).to_series().mean()
```

The tags cover the topics that come up again and again. When you set the share of comments for each theme against its share of likes, the result isn’t what you’d expect from an episode about superintelligence.

Show the Polars code

``` python
dumbbell(themes, "Theme", height=380)
```

Gray: share of all comments. Blue: share of all likes. A long line pointing right means the crowd rewards the theme far beyond how often it comes up.

Show the Polars code

``` python
table(
    themes.select(
        pl.col("tag").alias("Theme"),
        pl.col("n").alias("Comments"),
        pl.col("share_comments").alias("Share of comments"),
        pl.col("share_likes").alias("Share of likes"),
        pl.col("share_likes_ex_top").alias("Share of likes, top comment removed"),
        pl.col("hit_rate").alias("Hit rate (10+ likes)"),
        pl.format("{}–{}", (pl.col("low") * 100).round(1), (pl.col("high") * 100).round(1)).alias("95% interval (%)"),
    )
).fmt_percent(columns=["Share of comments", "Share of likes", "Share of likes, top comment removed", "Hit rate (10+ likes)"], decimals=1
).fmt_integer(columns="Comments"
).tab_source_note(f"Hit rate across all comments: {base_hit:.1%}. A comment can carry more than one theme.")
```

| Theme | Comments | Share of comments | Share of likes | Share of likes, top comment removed | Hit rate (10+ likes) | 95% interval (%) |
|----|----|----|----|----|----|----|
| Unplug & go back to the 90s | 197 | 1.4% | 30.0% | 11.7% | 7.1% | 4.3–11.6 |
| The people building it | 810 | 5.9% | 20.0% | 25.2% | 3.2% | 2.2–4.7 |
| Gallows humour | 924 | 6.7% | 13.4% | 16.8% | 1.3% | 0.7–2.3 |
| Pop-culture parallels | 445 | 3.2% | 7.8% | 9.9% | 2.7% | 1.5–4.7 |
| Fear & extinction | 996 | 7.3% | 7.8% | 9.8% | 2.9% | 2.0–4.2 |
| Data centres & resources | 505 | 3.7% | 1.7% | 2.2% | 1.6% | 0.8–3.1 |
| Faith & religion | 856 | 6.2% | 1.2% | 1.5% | 1.1% | 0.6–2.0 |
| Jobs & the economy | 263 | 1.9% | 0.6% | 0.8% | 2.3% | 1.0–4.9 |
| Praise for the episode | 167 | 1.2% | 0.6% | 0.7% | 7.2% | 4.2–12.1 |
| Hit rate across all comments: 1.9%. A comment can carry more than one theme. |  |  |  |  |  |  |

- **Nostalgia for an offline world is the clear winner.** Comments about switching off the internet and going back to the 90s are 1.4% of the section but earn 30% of all likes. The single most-liked comment (15,000 likes) asks for exactly that: *“I want the internet to get turned off and ai to get killed, we can go back to a world like the 90s.”* The result doesn’t depend on that one comment. With it removed, nostalgia still takes 12% of the remaining likes, and 7.1% of these comments reach 10+ likes, against 1.9% for the section as a whole.
- **People blame the builders, not the machine.** The episode frames the danger as an AI with goals nobody chose. The audience frames it as a few people. Comments about elites, AI CEOs and “the people behind it” are 5.9% of the section and take 20% of the likes: *“it’s really just like 5 dudes that have to sign a paper”* (7,000 likes), *“the actual problem is not the AI itself but the mental state of those who develop it”* (2,900 likes).
- **A few jokes go viral; most don’t land.** Gallows humour about the “18 months” timeline earns 13% of likes, thanks to a few big hits (*“I can’t wait 18 months can we speed this up”*, 5,500 likes). Its hit rate, though, is 1.3%, below the section average. Most jokes fall flat.
- **Earnest themes are heard but not amplified.** Faith comes up in 6.2% of comments, nearly as often as fear, and gets 1.2% of likes. Praise for the episode is the reverse case: it reliably collects a few likes (a 7.2% hit rate), but none of it goes viral.

69% of comments carry none of these tags. These are mostly short reactions, other languages, or one-off points, which is expected for keyword rules and a reason to treat the shares as lower bounds.

## 3. Did the warning push people to act, or to give up?

Soares ends with a call to action: governments can still stop this. If the episode worked as advocacy, comments asking for regulation, a treaty or a pause should be both common and popular.

Show the Polars code

``` python
stances = summarise(STANCES)
s = {r["tag"]: r for r in stances.iter_rows(named=True)}
act, resigned, skeptic = s["Calls to act"], s["Resigned"], s["Skeptical"]
mean_likes = (
    tagged.unpivot(index="like_count", on=list(STANCES), variable_name="tag", value_name="match")
    .filter("match").group_by("tag").agg(pl.col("like_count").mean().alias("mean_likes"))
)
m = dict(mean_likes.iter_rows())
```

Show the Polars code

``` python
dumbbell(stances, "Reaction", height=220, fmt=PCT1)
```

The three reactions are similar in size (gray dots). Resigned comments collect about twice the likes of calls to act, and skeptics get about a quarter of their share of comments.

They aren’t. The three reactions are about the same size. Calls to act make up 2.7% of comments, resigned comments (“too late”, “humanity is cooked”, “I’m just going to live my life”) 2.2%, and skeptical ones 2.6%. The difference is in what the crowd amplified:

- **Resignation got the big numbers.** Resigned comments average 6.0 likes, against 2.5 for calls to act, and take 2.5% of all likes against 1.3%. The everyday hit rates are close (2.9% vs 2.4%, with overlapping intervals). So this isn’t “nobody likes calls to act”. The comments the crowd pushed to the top were fatalistic. The most-liked call to act, the bridge analogy (*“whether experts argue it’s a 90% or a 30% chance of collapse… shut down the bridge”*, 447 likes), would rank behind four jokes about the timeline.
- **Skeptics speak but aren’t backed.** Their hit rate is 1.4%, below the section average, and they get 0.7% of likes. Their one breakout is a question, not a rebuttal: *“If AI solved 50 years of math equations, where is the cure for cancer?”* (294 likes).

**What this means:** few viewers rejected the warning, but the reaction they amplified was helplessness, not a task. A message like this needs a concrete, small next step to pull people from “it’s over” to “here’s what I can do”.

## 4. Is the reply section a debate or a pile-on?

Show the Polars code

``` python
threads = (
    replies.group_by("thread_id")
    .agg(replies=pl.len(), repliers=pl.col("author_id").n_unique(), reply_authors=pl.col("author_id"))
    .join(
        comments.select(pl.col("id").alias("thread_id"), "text", "like_count", op=pl.col("author_id")),
        on="thread_id",
    )
    .with_columns(op_returned=pl.col("op").is_in(pl.col("reply_authors")))
    .drop("reply_authors")
    .sort("replies", descending=True)
)

# Likes vs replies across every comment, including the ones nobody answered.
spearman = (
    comments.join(threads.select(pl.col("thread_id").alias("id"), "replies"), on="id", how="left")
    .select(pl.corr(pl.col("like_count"), pl.col("replies").fill_null(0), method="spearman"))
    .item()
)

# Two-way exchanges: replies that open with @handle, matched to the reverse direction.
mentions = replies.select(
    "thread_id",
    src=pl.col("author").str.strip_prefix("@"),
    dst=pl.col("text").str.extract(r"^\W*@([\w.\-]+)", 1),
).drop_nulls("dst")
exchanges = (
    mentions.filter(pl.col("src") != pl.col("dst"))
    .with_columns(a=pl.min_horizontal("src", "dst"), b=pl.max_horizontal("src", "dst"))
    .group_by("thread_id", "a", "b")
    .agg(messages=pl.len(), directions=pl.col("src").n_unique())
    .filter(pl.col("directions") == 2)
)
n_exchanges = exchanges.height
n_long = exchanges.filter(pl.col("messages") >= 4).height
big = threads.row(0, named=True)
op_rate = threads["op_returned"].mean()
n_big_threads = threads.filter(pl.col("replies") >= 50).height
```

Replies go where the likes are. 17 threads drew 50 or more replies, and every one of them started from one of the 21 most-liked comments. Across all comments, the link between likes and replies is moderate (Spearman ρ = 0.32), because most comments get neither.

Show the Polars code

``` python
table(
    threads.head(8).select(
        pl.col("text").str.replace_all(r"\s+", " ")
        .pipe(lambda t: pl.when(t.str.len_chars() > 110)
              .then(t.str.slice(0, 110).str.replace(r"\s\S*$", "") + " …")
              .otherwise(t))
        .alias("Comment"),
        pl.col("like_count").alias("Likes"),
        pl.col("replies").alias("Replies"),
        pl.col("repliers").alias("People replying"),
        pl.when("op_returned").then(pl.lit("Yes")).otherwise(pl.lit("No")).alias("Author replied?"),
    )
).fmt_integer(columns=["Likes", "Replies", "People replying"]
).cols_width({"Comment": "55%"})
```

| Comment | Likes | Replies | People replying | Author replied? |
|----|----|----|----|----|
| I want the internet to get turned off and ai to get killed, we can go back to a world like the 90s. Renting … | 15,000 | 993 | 833 | Yes |
| I can't wait 18 months can we speed this up | 5,500 | 434 | 371 | No |
| It’s amazing. When you step off the Internet. Everything goes back to normal. | 5,000 | 326 | 242 | Yes |
| I love how people say "humanity has to act" when its really just like 5 dudes that have to sign a paper | 7,000 | 272 | 220 | No |
| We are in that part of the movie where the scientists are warning us. | 4,800 | 166 | 131 | No |
| its wild how theres billions of us and like 100 people controlling everything, how do we just sit by and let … | 1,000 | 144 | 118 | Yes |
| Can someone explain to me, if we are doing this much, where is the cure to cancer? Unless we've been hiding … | 495 | 141 | 102 | No |
| I feel like 18 months ago somebody else said we have 18 months | 887 | 120 | 81 | No |

The biggest thread had 993 replies from 833 different people. Almost none of them were answering each other: nearly everyone came, added a line and left. Across all 889 threads, I found 224 cases where two people replied to each other by name, and only 24 of those lasted four messages or more. The original author came back to their own thread in 23% of cases.

The longest exchanges are revealing. In one, a commenter makes a careful case: *“Whether the odds are 10% or 90% isn’t the problem. The problem is that the chance exists.”* The reply is *“you have no clue what you’re talking about”*. The two trade ten messages and neither one moves.

**What this means:** the reply section works as a place to agree, not to persuade. If a campaign wants to reach skeptics, a YouTube thread isn’t where it will happen.

## 5. How far into a two-hour episode did people get?

Show the Polars code

``` python
cited = (
    comments.select(
        "like_count",
        stamp=pl.col("text").str.extract_all(r"(?:^|[\s(@])(\d{1,2}:\d{2}(?::\d{2})?)\b"),
    )
    .explode("stamp")
    .drop_nulls("stamp")
    .with_columns(parts=pl.col("stamp").str.strip_chars().str.strip_chars("(@").str.split(":").cast(pl.List(pl.Int32)))
    .with_columns(
        minute=pl.when(pl.col("parts").list.len() == 3)
        .then(pl.col("parts").list[0] * 60 + pl.col("parts").list[1] + pl.col("parts").list[2] / 60)
        .otherwise(pl.col("parts").list[0] + pl.col("parts").list[1] / 60)
    )
    .filter(pl.col("minute") <= 130)  # drops clock times and typos past the episode's end
)
median_minute = cited["minute"].median()
first_half_share = cited.select((pl.col("minute") < 60).mean()).item()
n_cited = cited.height

bins = (
    cited.group_by(minute_bin=(pl.col("minute") // 10 * 10).cast(pl.Int32))
    .agg(mentions=pl.len())
    .sort("minute_bin")
    .with_columns(label=pl.format("{}–{}", "minute_bin", pl.col("minute_bin") + 10))
)
```

Viewers often quote a timestamp to point at a moment (“32:13 A good analogy is…”). The 599 timestamps quoted in comments show how far into the episode the commenters got.

Show the Polars code

``` python
finish(
    bins.hvplot.bar(x="label", y="mentions", color=COBALT, height=300, responsive=True),
    xlabel="Minute of the episode", ylabel="Timestamps quoted",
)
```

Timestamps quoted in comments, grouped into 10-minute blocks of the episode.

Attention drops sharply after the opening and then levels off. The median moment quoted is minute 36, and 67% of quoted moments come from the first hour. Commenters place the discussion of solutions around the 1 h 30 mark, where far fewer of them were still engaged. The most-liked comment about it reads *“If the solution 1:31:55 is governments, we are dead.”*

**What this means:** in a long interview, the call to action belongs in the first hour, while most of the audience is still there, not at the end.

## What I’d tell the people behind the message

1.  **Lead with who decides, not how the AI thinks.** The audience responds to a picture of a few powerful people gambling with everyone’s future. That picture is already in their heads, and it fits the argument for a treaty.
2.  **Give the fear a task.** Few viewers pushed back on the warning, but the reactions the crowd amplified were fatalistic, at about twice the likes per comment of calls to act. A specific, low-effort action, named early, is the gap to close.
3.  **Don’t expect to convert skeptics in the comments.** They’re a small, unrewarded minority, and threads produce almost no two-way discussion.
4.  **Move the ask forward.** Most quoted moments come from the first hour, and the policy discussion comes after it.

## Limits of this analysis

- Keyword tags miss sarcasm, misspellings and the 6% of comments written in non-Latin scripts. The shares are best read as lower bounds and comparisons, not exact counts.
- YouTube shows like counts above 1,000 rounded, so the largest values are approximate. The hit rate doesn’t depend on those values.
- The data is a snapshot from 20 December 2026. Likes keep accumulating, mostly on comments that are already popular.
- Comments are a self-selected group: the people moved to write, not everyone who watched.
