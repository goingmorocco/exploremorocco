# VisitingAgadir.com

Travel blog about Agadir and the Souss-Massa region, for travelers from the US.

## Writing posts
Open **/admin/** on the live site, sign in with your GitHub token, and use the post editor.
Saving a post rebuilds and redeploys the site automatically (about 2 minutes).

## How it works
- `src/content/posts/*.md` – one Markdown file per post (front matter + text).
- `src/builder/` – the build script, styles and scripts.
- `src/admin/` – the admin dashboard (Sveltia CMS) and its settings.
- `images/uploads/` – photos and videos uploaded from the admin.
- `.github/workflows/build.yml` – on every change, builds the site and publishes it to
  GitHub Pages (`main`) and Hostinger (`hostinger` branch).

Generated files (`index.html`, `posts/`, `assets/`, `admin/` …) are overwritten by the build: edit the sources in `src/` instead.
