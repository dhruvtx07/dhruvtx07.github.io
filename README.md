# Dhruv Thakur — Software Engineer Portfolio

Personal portfolio for **Dhruv Thakur**, a Full Stack Developer focused on scalable web applications, backend systems, real-time experiences, cloud integrations, and AI-powered products.

## Links

- [Portfolio](https://dhruvtx07.github.io/)
- [GitHub](https://github.com/dhruvtx07)
- [LinkedIn](https://www.linkedin.com/in/dhruvtx/)
- [Email](mailto:dhruvtxdev@gmail.com)

## Featured projects

### AssessLy — Smart Assessment Platform

A full-stack assessment platform for creating, publishing, and conducting live quizzes. Teachers can manage quizzes and analytics; students get timed attempts, instant results, leaderboards, and performance history. Socket.IO powers recoverable real-time sessions, while AI features help generate questions and learning insights.

- [Frontend code](https://github.com/dhruvtx07/assessly_quiz_app)
- [Live demo](https://assessly-dhruvthakur.duckdns.org/)
- Stack: React, TypeScript, Node.js, Express, Socket.IO, Prisma

### PrepLy — AI Interview Preparation

An AI-powered interview-preparation workspace that creates a tailored plan from a job description and candidate profile. Its persistent background jobs, Server-Sent Events updates, and reload recovery make long-running AI generation reliable and transparent.

- [Frontend code](https://github.com/dhruvtx07/preply_frontend)
- [Backend code](https://github.com/dhruvtx07/preply_backend)
- [Live demo](https://preply-dhruvthakur.duckdns.org/)
- Stack: React, Vite, Node.js, Express, MariaDB, Gemini AI

## Features

- Responsive, accessible design built with semantic HTML, custom CSS, and vanilla JavaScript.
- Profile, repository, contribution-heatmap, and LeetCode data cached locally for fast, dependable page loads.
- Featured project cards with screenshots, curated descriptions, technology tags, source links, and live-demo links.
- Automatically generated “More on GitHub” repository list.
- Scroll-reveal animations, responsive navigation, dark visual styling, and downloadable resume.

## Tech stack

- HTML5, CSS3, JavaScript (ES6+)
- Feather Icons and Google Fonts
- GitHub REST API and LeetCode GraphQL API
- Python and GitHub Actions for scheduled data refreshes

## Project structure

```text
.
├── index.html                    # Portfolio markup and personal content
├── css/styles.css                # Styles and responsive layout
├── js/main.js                    # Data loading and project-card rendering
├── js/animations.js              # Interactive and scroll animations
├── assets/
│   ├── images/                   # Photos, logos, and project screenshots
│   └── Resume/                   # Downloadable resume
├── data/
│   ├── projects.json             # Generated repository/project data
│   ├── project-overrides.json    # Curated featured-project content
│   ├── github-profile.json       # Cached GitHub profile data
│   ├── github-heatmap.svg        # Cached GitHub contribution heatmap
│   └── leetcode-profile.json     # Cached LeetCode profile data
├── update_data.py                # Refreshes cached data from source APIs
└── .github/workflows/            # Scheduled GitHub Actions refresh
```

## Run locally

No build step is required.

```bash
git clone https://github.com/dhruvtx07/dhruvtx07.github.io.git
cd dhruvtx07.github.io
python -m http.server 8000
```

Open `http://localhost:8000` in a browser. You can also use any static-file server, such as `npx serve .`.

## Managing project cards

Projects are sourced from Dhruv’s public GitHub repositories. `data/project-overrides.json` controls which repositories receive a featured card and provides their refined presentation.

1. Add an entry keyed by the repository’s exact name in `data/project-overrides.json`.
2. Include `displayName`, `description`, `tech`, and optionally `image`, `icon`, and `extraLinks`.
3. Run `python update_data.py` to regenerate `data/projects.json`.

Example:

```json
{
  "repository_name": {
    "displayName": "Project title",
    "description": "A concise explanation of the project and its impact.",
    "tech": ["React", "Node.js"],
    "image": "assets/images/projects/project-preview.png",
    "icon": "code",
    "extraLinks": [
      { "label": "Live Demo", "url": "https://example.com", "icon": "external-link" }
    ]
  }
}
```

The main repository link is rendered as **Frontend Code**. Additional links can be used for a backend repository, deployed demo, or documentation. Repositories listed in `PROJECT_EXCLUDED_REPOS` in `update_data.py` are omitted from the Projects section.

## Refreshing cached data

Run the updater locally:

```bash
python update_data.py
```

The GitHub Actions workflow also runs on a daily schedule and commits refreshed data under `data/`. If GitHub API rate limits are encountered locally, wait and run the command again, or authenticate the request through the updater’s supported token configuration.

## Deployment

The site is a static portfolio and can be hosted with GitHub Pages or any static hosting provider.

For GitHub Pages:

1. Push the repository to GitHub.
2. In **Settings → Pages**, deploy from the default branch and the repository root.
3. If using a custom domain, replace the value in `CNAME` with that domain before deploying.

## License

This project is available under the [MIT License](LICENSE).
