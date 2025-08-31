
## What is does

Keeps me posted based on one or more searches/scrapes or RSS feeds that within a thread belong to a given context. In this context i want to find NEW information (like new packages releases, new hacks or breaks, new discoveries, new models) and i want to be informed in a relevant nice to listen to format. This way, i keep getting informed based on what's new, but the system should find out what i have seen before in the last 2 weeks, and not mention that again. So i keep getting NEWs instead of OLDs. 

## epics and userstories

### Registration and Authentication
Users authenticate themselves using an email and  a password because i clicking on email for authentication. 
Users provide a name and an email adress upon registration so we can adres them and prevent abuse.
The system sends a validation email with a jwt code inside a hyperlink ferering to this server so the user can click on the link and be validated. 
The system checks the jwt code for authenticity for it being us  (PSK is enough, read it from the .env) so we know the code we sent is valid without having a batch of codes we maintain in the database. 
Users can setup a an openai compatible URL, api key and model to use as a default for all threads

### Threads
Users can manage threads, which means they can create a new one, view/edit/debug it and delete it so they can fully manage the lifecycle of a thread. 
Users can manage RSS sources for a thread so that the system can automatically subscribe to the feeds, harves new items and add those to the 'content' of the thread. 
Users can manage search queries that are automatically executed like RSS feeds to search for news and add the returning NEW pages to the content of the thread. 
Users can manage a webhook for pushed content that will save NEW information sent to the webhook as content in the threat 
Users can edit an instruction per thread that will tell an LLM how to produce it's output based on the NEW items and whether or not the previous output should be included  (using an $PREVIOUS$ template in the prompt) 
Users can manage the open compatible URL, apikey and model per thread so they can use different keys for different threads 
Users can manage the interval per source on how often to query that specific source, so they can combine short frequent updated sources (like PyPI every 5 minutes) together with longer expensive sources (like blogs every 6 hours). The system respects HTTP rate limiting status codes (429, 503) and implements exponential backoff when sources are rate limited.
Users can see and troubleshoot all data in and out per thread, and see a log of all requests to aid in troubleshooting and so forth. When sources go offline or fail, this is visible in the debug track and generates content alerts like "Your subscribed feed XYZ hasn't responded even after retries".
Users can be notified per email or NTFY or webhook on output and error messages. Different signaling can be used for different purposes. 
The system will every minute iterate over all sources of all threads of all users to find "dirty" sources that need updating, gather the output, process it's items to accumulate more 'content' for the thread and mark the source clean on succesful parsing of it's content. After the processing of the LLM the link to the output as well as the output may be forwarded to a user configurable thread specific webhook for further processing, or it may have ask for notification on NTFY or email. In such a notification a link is included to human readable webpage. 
Users visiting the human readable output can read the article, mark it seen/unseen, add comments to further instruct the LLM the next time (that should be included in the LLM prompt via $USERFEEDBACK$). 
The user may share the shareable output link, the output directly (copy as markdown, copy as html, copy as txt) or convert it using elevenlabs for TTS so the user can read it there.   
The System will run at user-configurable intervals per source to check for new content and generate output when needed. It will collect all the content and combine that as plain text or markdown to format it according to the template the user has defined for the thread and send it to the LLM. The user may set the option to keep the last N days of output that are included so the LLM can semantically VALIDATE that items haven't been seen before. The system performs hard deduplication based on publication datetime stamps and source identifiers, while the LLM handles semantic deduplication of similar content from different sources.
Anonymous users that click on shared output can see the output, but not the entire thread, and can never change anything in the settings for the user. The link doesn't authenticate users, it's just a link to a specific output feed. 


## project requirements 

a) start with fast-api for the web part 
b) create MCP for AI workflows and run/integrate with fast-api using pypi installable packages targetted at combining MCP and fast-api 
c) use a local postgres database named 'postgres' in the docker-compose 
d) use docker-compose.yaml for using `docker compose` or `edwh` to manage the services environment. 
e) use `edwh setup` or `ew local.setup` that will invoke the `@task` decorated `setup` function in `tasks.py` using fabric or `edwh`.
f) this setup should create/update settings in the `.env` in this folder by using sane defaults and asking the user to override them and provide details on the setting. Use the `edwh.check_env` for that.  
g) the environment settings saved in .env are used in the docker-compose file
h) no settings (like passwords, domains, users etc) are stored ANYWHERE ELSE but in the .env file. 
i) the .env file is ignore in git
j) all other relevant files (source, documentation) MUST be in git 
k) use bootstrap 5, preferably with htmx for updates. Ensure full mobile responsiveness across mobile, tablet, desktop, and widescreen. Include dark/light mode toggle and selectable fonts for accessibility (visually impaired and cognitively impaired users).
l) don't serialize json to the frontend if you can, avoid using javascript at all cost! 
m) whenever new content is added to a thread, it must be NEW, which means that the system ought to take care to deduplicate input. This should be based on sane settings: (like iso datetime + package name as a key for a pypi RSS ) or cleaned uri's of RSS files together with iso datetime stamps to identifiy new items (because titles can change and all). hashes of these identifers MUST NOT be seen before. NEW is defined as content with publication datetime stamps that haven't been processed before. The system should deduplicate sources across users (e.g., if multiple users monitor PyPI, fetch once and share the data).
o) openai compatibility is great as this allows for ollama, perplexity, openrouter and more. Use openrouter.ai as the standard. 
p) apply MVC paradigms to the webserver. real business logic should never be in the webservers controllers, but in a model file instead.
q) include export/backup functionality: export thread configurations (JSON/YAML), OPML export for RSS feeds, backup/restore user settings, and thread template sharing capabilities.
  


# News Aggregator and Intelligence System

## What it does

Keeps you posted based on one or more searches/scrapes or RSS feeds within a thread context. The system finds NEW information (like new package releases, new hacks or breaks, new discoveries, new models) and informs you in a relevant, nice-to-listen-to format. 

The system tracks what you've seen before in the last 2 weeks and avoids mentioning the same information again, ensuring you keep getting NEWs instead of OLDs.

## Features and User Stories

### Registration and Authentication
- Users authenticate using email and password
- Registration requires name and email address
- Validation via email with JWT code in hyperlink
- JWT validation using PSK from .env file
- OpenAI compatible URL, API key, and model setup as defaults

### Threads Management
- Create, view, edit, debug, and delete threads
- Manage RSS sources with automatic subscription and harvesting
- Manage search queries that execute automatically and add new pages to thread content
- Webhook management for pushed content
- Per-thread instructions for LLM output generation with $PREVIOUS$ template support
- Per-thread OpenAI compatible URL, API key, and model settings
- Configurable intervals per source (e.g., PyPI every 5 minutes, blogs every 6 hours)
- Respects HTTP rate limiting (429, 503) with exponential backoff
- Full troubleshooting data and request logs
- Email, NTFY, or webhook notifications for output and errors
- Shared output links for anonymous users (read-only access)

### Content Processing
- System iterates over all sources every minute to find "dirty" sources needing updates
- Processes items to accumulate content and marks sources clean on successful parsing
- Combines content as plain text or markdown according to user-defined templates
- Sends formatted content to LLM for processing
- User-configurable option to keep last N days of output for semantic validation
- Hard deduplication based on publication timestamps and source identifiers
- Semantic deduplication handled by LLM for similar content from different sources
- Output forwarding to user-configurable webhooks
- Human-readable output with marking capabilities and user feedback ($USERFEEDBACK$)
- Content sharing options (markdown, HTML, TXT, TTS via ElevenLabs)

### Technical Requirements
- FastAPI for web framework
- MCP integration for AI workflows
- Local PostgreSQL database named 'postgres'
- Docker Compose for service management
- `edwh setup` or `ew local.setup` for initial configuration
- Environment settings in .env file only (git ignored)
- Bootstrap 5 with HTMX for UI updates
- Full mobile responsiveness with dark/light mode toggle
- Accessible fonts for visually and cognitively impaired users
- Minimal JavaScript usage
- Cross-user source deduplication
- OpenAI compatibility (Ollama, Perplexity, OpenRouter, etc.)
- MVC architecture with business logic in model files
- Export/backup functionality (JSON/YAML, OPML, user settings)
