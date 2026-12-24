# bluesailnyc.com

The source of [bluesailnyc.com](https://bluesailnyc.com), the site of Blue Sail Technologies: an AI-native company founded in January 2025 to work at the frontier of AI coding, agents and AI-run infrastructure, on a platform that has been hybrid cloud from the start. The company's other address, nyc-blue-sail.com, redirects to it, and this repository carries that name.

There is no framework and nothing to install. A Python script builds the pages, a second one checks them, and both use only the standard library (Python 3.9 or later).

```
python3 build.py            # writes dist/
python3 verify.py           # exits 1 if any check fails
python3 build.py --serve    # builds, then serves dist/ on http://127.0.0.1:8378
```

## The list of technologies is data

`data/technologies.py` holds every row of the Technologies page: the name, where Blue Sail ran it, what it was used for, and the case study that describes it. A technology goes on the list only if Blue Sail ran it or wrote software with it, and a repository or the founder's own record shows that.

The page, the cards on the home page and the counts are all generated from that file. Nothing on the list is typed into a page, so the count on the home page cannot drift from the list.

## Every number has one source

No page contains a typed number. Each figure is a named entry in `facts.py` with a note saying where it comes from, and a page asks for it by name:

```
{{f:tech_total}} technologies in {{fw:tech_groups}} groups.  ->  73 technologies in seven groups.
```

`build.py` stops on a name it does not know and on a fact no page shows. `verify.py` then reads the built pages and fails if

- a number appears in prose that is not a listed fact;
- the technology rows on the built page do not add up to the counts in `facts.py`;
- a figure differs from the same figure on [theclamlife.com](https://theclamlife.com), the founder's portfolio, where the case studies are. The check reads that site's `facts.py` when its repository is checked out beside this one;
- a link to a case study names a page or an anchor that the portfolio's build does not have;
- a link, an anchor or an asset does not resolve;
- a page uses inline script or style, or loads anything from another origin (the server's Content-Security-Policy would block it anyway);
- a page, with its CSS, JavaScript and images, weighs more than the budget in `facts.py`;
- text contrast in either theme falls below 4.5 to 1;
- anything that looks like an account number, an IP address or an email address appears in the source or the output.

The list of every fact, with its source, is published on the site's About page.

## Layout

| Path | What it holds |
|---|---|
| `content/` | One file per page: a comment block of metadata, then the body |
| `templates/` | The page shell and the two drawings of the logo |
| `assets/` | One stylesheet, two small scripts, the icon and the share image. Each is served under a name that contains its hash |
| `data/technologies.py` | The rows of the Technologies page |
| `facts.py` | Every number and link the site shows. Figures shared with the portfolio are kept apart from the ones counted here |
| `build.py` | Builds `dist/` |
| `verify.py` | Checks `dist/` |
| `tools/og.py` | Redraws the share image. Run by hand; it needs Chrome |

## How a change reaches the site

The site is served by the same small server on AWS as the portfolio, and it is released the same way.

1. A push to `main` runs the build and the checker in GitHub Actions.
2. The output is uploaded to S3 as one archive named for the commit, under this site's own prefix.
3. The workflow points this site's preview at that commit, and the server unpacks it and switches a symbolic link. A test then fetches `/deploy.json` from the preview and fails the run unless it reports the new commit.
4. Promoting a commit to the live site is a second workflow, started by hand.

GitHub Actions signs in to AWS with OIDC, in roles that are limited to this site: they can upload its releases, move its two pointers and start one fixed command on the server. They cannot publish the portfolio, and the portfolio's roles cannot publish this site. No AWS key is stored in this repository, in its settings or on the server. The server, its network and its configuration are in [aws-infra](https://github.com/mcman2017/aws-infra).

## How it was written

The founder planned the site, chose what it says and reviewed every page. An AI coding agent wrote most of the code and the first drafts, working to that plan, and its commits carry a co-author line. That is how Blue Sail builds everything, and the site says so on its first page.
