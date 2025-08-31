# News Aggregator and Intelligence System

## What it does

Keeps you posted based on one or more searches/scrapes or RSS feeds within a thread context. The system finds NEW information (like new package releases, new hacks or breaks, new discoveries, new models) and informs you in a relevant, nice-to-listen-to format. 

The system tracks what you've seen before in the last 2 weeks and avoids mentioning the same information again, ensuring you keep getting NEWs instead of OLDs.

## User Stories

### Registration and Authentication
- Users authenticate themselves using an email and a password because I clicking on email for authentication
- Users provide a name and an email address upon registration so we can address them and prevent abuse
- The system sends a validation email with a JWT code inside a hyperlink referring to this server so the user can click on the link and be validated
- The system checks the JWT code for authenticity for it being us (PSK is enough, read it from the .env) so we know the code we sent is valid without having a batch of codes we maintain in the database
- Users can setup an OpenAI compatible URL, API key and model to use as a default for all threads

### Threads Management
- Users can manage threads, which means they can create a new one, view/edit/debug it and delete it so they can fully manage the lifecycle of a thread
- Users can manage RSS sources for a thread so that the system can automatically subscribe to the feeds, harvest new items and add those to the 'content' of the thread
- Users can manage search queries that are automatically executed like RSS feeds to search for news and add the returning NEW pages to the content of the thread
- Users can manage a webhook for pushed content that will save NEW information sent to the webhook as content in the threat
- Users can edit an instruction per thread that will tell an LLM how to produce its output based on the NEW items and whether or not the previous output should be included (using an $PREVIOUS$ template in the prompt)
- Users can manage the OpenAI compatible URL, API key and model per thread so they can use different keys for different threads
- Users can manage the interval per source on how often to query that specific source, so they can combine short frequent updated sources (like PyPI every 5 minutes) together with longer expensive sources (like blogs every 6 hours). The system respects HTTP rate limiting status codes (429, 503) and implements exponential backoff when sources are rate limited
- Users can see and troubleshoot all data in and out per thread, and see a log of all requests to aid in troubleshooting and so forth. When sources go offline or fail, this is visible in the debug track and generates content alerts like "Your subscribed feed XYZ hasn't responded even after retries"
- Users can be notified per email or NTFY or webhook on output and error messages. Different signaling can be used for different purposes

### Content Processing
- The system will every minute iterate over all sources of all threads of all users to find "dirty" sources that need updating, gather the output, process its items to accumulate more 'content' for the thread and mark the source clean on successful parsing of its content. After the processing of the LLM the link to the output as well as the output may be forwarded to a user configurable thread specific webhook for further processing, or it may have ask for notification on NTFY or email. In such a notification a link is included to human readable webpage
- Users visiting the human readable output can read the article, mark it seen/unseen, add comments to further instruct the LLM the next time (that should be included in the LLM prompt via $USERFEEDBACK$)
- The user may share the shareable output link, the output directly (copy as markdown, copy as HTML, copy as TXT) or convert it using ElevenLabs for TTS so the user can read it there
- The System will run at user-configurable intervals per source to check for new content and generate output when needed. It will collect all the content and combine that as plain text or markdown to format it according to the template the user has defined for the thread and send it to the LLM. The user may set the option to keep the last N days of output that are included so the LLM can semantically VALIDATE that items haven't been seen before. The system performs hard deduplication based on publication datetime stamps and source identifiers, while the LLM handles semantic deduplication of similar content from different sources
- Anonymous users that click on shared output can see the output, but not the entire thread, and can never change anything in the settings for the user. The link doesn't authenticate users, it's just a link to a specific output feed

## Project Requirements

### Technical Architecture
- Start with FastAPI for the web part
- Create MCP for AI workflows and run/integrate with FastAPI using PyPI installable packages targeted at combining MCP and FastAPI
- Use a local PostgreSQL database named 'postgres' in the docker-compose
- Use docker-compose.yaml for using `docker compose` or `edwh` to manage the services environment
- Use `edwh setup` or `ew local.setup` that will invoke the `@task` decorated `setup` function in `tasks.py` using fabric or `edwh`
- This setup should create/update settings in the `.env` in this folder by using sane defaults and asking the user to override them and provide details on the setting. Use the `edwh.check_env` for that
- The environment settings saved in .env are used in the docker-compose file
- No settings (like passwords, domains, users etc) are stored ANYWHERE ELSE but in the .env file
- The .env file is ignored in git
- All other relevant files (source, documentation) MUST be in git
- Use Bootstrap 5, preferably with HTMX for updates. Ensure full mobile responsiveness across mobile, tablet, desktop, and widescreen. Include dark/light mode toggle and selectable fonts for accessibility (visually impaired and cognitively impaired users)
- Don't serialize JSON to the frontend if you can, avoid using JavaScript at all cost
- Apply MVC paradigms to the webserver. Real business logic should never be in the webservers controllers, but in a model file instead

### Content Processing Requirements
- Whenever new content is added to a thread, it must be NEW, which means that the system ought to take care to deduplicate input. This should be based on sane settings: (like ISO datetime + package name as a key for a PyPI RSS) or cleaned URIs of RSS files together with ISO datetime stamps to identify new items (because titles can change and all). Hashes of these identifiers MUST NOT be seen before. NEW is defined as content with publication datetime stamps that haven't been processed before. The system should deduplicate sources across users (e.g., if multiple users monitor PyPI, fetch once and share the data)
- OpenAI compatibility is great as this allows for Ollama, Perplexity, OpenRouter and more. Use OpenRouter.ai as the standard
- Include export/backup functionality: export thread configurations (JSON/YAML), OPML export for RSS feeds, backup/restore user settings, and thread template sharing capabilities

