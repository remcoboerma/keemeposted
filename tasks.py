from pathlib import Path
import edwh
from edwh import improved_task as task
from invoke import Context

@task(
    help={
        'verbose': 'Show detailed setup information'
    },
    hookable=True
)
def setup(c: Context, verbose=False):
    """
    Setup News Aggregator - Create configuration for the application
    """
    
    if verbose:
        print("🚀 Setting up News Aggregator")
        print("=" * 50)
    
    try:
        # Define config file location (project-local .env file)
        config_dotenv = Path(".env")
        
        # Check existing configuration
        existing_config = {}
        if config_dotenv.exists():
            # Load existing values
            from dotenv import dotenv_values
            existing_config = dotenv_values(config_dotenv)
            
            # Check if configuration is complete
            required_fields = ['POSTGRES_PASSWORD', 'SECRET_KEY', 'DEFAULT_OPENAI_KEY']
            config_complete = all(
                existing_config.get(field) and existing_config[field].strip() 
                for field in required_fields
            )
            
            if config_complete and not verbose:
                print("✅ Configuration already complete!")
                return {
                    'success': True,
                    'message': 'Configuration already up to date',
                    'changed': False,
                    'config': existing_config
                }
        
        print("🔧 Setting up News Aggregator environment...")
        
        # Database configuration
        postgres_db = edwh.check_env(
            key="POSTGRES_DB",
            default="postgres",
            comment="PostgreSQL database name",
            env_path=config_dotenv,
        )
        
        postgres_user = edwh.check_env(
            key="POSTGRES_USER",
            default="postgres",
            comment="PostgreSQL username",
            env_path=config_dotenv,
        )
        
        postgres_password = edwh.check_env(
            key="POSTGRES_PASSWORD",
            default="your_secure_password_here",
            comment="PostgreSQL password - CHANGE THIS!",
            env_path=config_dotenv,
        )
        
        postgres_host = edwh.check_env(
            key="POSTGRES_HOST",
            default="db",
            comment="PostgreSQL host (use 'db' for docker-compose)",
            env_path=config_dotenv,
        )
        
        postgres_port = edwh.check_env(
            key="POSTGRES_PORT",
            default="5432",
            comment="PostgreSQL port",
            env_path=config_dotenv,
        )
        
        # Security configuration
        secret_key = edwh.check_env(
            key="SECRET_KEY",
            default="your_secret_key_for_jwt_here_CHANGE_THIS_IN_PRODUCTION",
            comment="JWT secret key - MUST be changed in production!",
            env_path=config_dotenv,
        )
        
        # Email configuration
        smtp_server = edwh.check_env(
            key="SMTP_SERVER",
            default="smtp.gmail.com",
            comment="SMTP server for email notifications",
            env_path=config_dotenv,
        )
        
        smtp_port = edwh.check_env(
            key="SMTP_PORT",
            default="587",
            comment="SMTP port (587 for TLS, 465 for SSL)",
            env_path=config_dotenv,
        )
        
        smtp_username = edwh.check_env(
            key="SMTP_USERNAME",
            default="your_email@gmail.com",
            comment="SMTP username (usually your email)",
            env_path=config_dotenv,
        )
        
        smtp_password = edwh.check_env(
            key="SMTP_PASSWORD",
            default="your_app_password",
            comment="SMTP password (use app password for Gmail)",
            env_path=config_dotenv,
        )
        
        # Redis configuration
        redis_url = edwh.check_env(
            key="REDIS_URL",
            default="redis://redis:6379/0",
            comment="Redis connection URL for background tasks",
            env_path=config_dotenv,
        )
        
        # OpenAI configuration
        default_openai_url = edwh.check_env(
            key="DEFAULT_OPENAI_URL",
            default="https://openrouter.ai/api/v1",
            comment="Default OpenAI-compatible API URL",
            env_path=config_dotenv,
        )
        
        default_openai_key = edwh.check_env(
            key="DEFAULT_OPENAI_KEY",
            default="your_openrouter_key",
            comment="Default OpenAI API key",
            env_path=config_dotenv,
        )
        
        default_openai_model = edwh.check_env(
            key="DEFAULT_OPENAI_MODEL",
            default="anthropic/claude-3-haiku",
            comment="Default model to use",
            env_path=config_dotenv,
        )
        
        # Application configuration
        app_domain = edwh.check_env(
            key="APP_DOMAIN",
            default="localhost:8000",
            comment="Domain where the app is hosted",
            env_path=config_dotenv,
        )
        
        app_protocol = edwh.check_env(
            key="APP_PROTOCOL",
            default="http",
            comment="Protocol (http for local, https for production)",
            env_path=config_dotenv,
        )
        
        # Build DATABASE_URL
        database_url = f"postgresql://{postgres_user}:{postgres_password}@{postgres_host}:{postgres_port}/{postgres_db}"
        edwh.check_env(
            key="DATABASE_URL",
            default=database_url,
            comment="Complete database connection URL",
            env_path=config_dotenv,
        )
        
        print("✅ Environment setup complete!")
        print(f"📁 Configuration saved to: {config_dotenv.absolute()}")
        print("\n🚀 Next steps:")
        print("1. Review and update the .env file with your actual values")
        print("2. Run: docker compose up -d db")
        print("3. Run: ew local.init_db")
        print("4. Run: docker compose up")
        
        return {
            'success': True,
            'message': 'Setup completed successfully',
            'changed': True,
            'config_file': str(config_dotenv.absolute())
        }
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        return {
            'success': False,
            'error': str(e)
        }

@task
def init_db(c: Context):
    """Initialize database with Alembic"""
    print("🗄️ Initializing database...")
    
    try:
        # Check if alembic is already initialized
        alembic_dir = Path("alembic")
        if not alembic_dir.exists():
            print("📝 Initializing Alembic...")
            c.run("alembic init alembic")
        
        print("📝 Creating initial migration...")
        c.run("alembic revision --autogenerate -m 'Initial migration'")
        
        print("🚀 Applying migration...")
        c.run("alembic upgrade head")
        
        print("✅ Database initialized successfully!")
        
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        raise

@task
def migrate(c: Context):
    """Create and apply database migration"""
    print("🔄 Creating database migration...")
    
    try:
        c.run("alembic revision --autogenerate -m 'Auto migration'")
        c.run("alembic upgrade head")
        print("✅ Migration complete!")
        
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        raise

@task
def dev(c: Context):
    """Start development environment"""
    print("🚀 Starting development environment...")
    c.run("docker compose up --build")

@task
def start_db(c: Context):
    """Start only the database service"""
    print("🗄️ Starting database...")
    c.run("docker compose up -d db")

@task
def stop(c: Context):
    """Stop all services"""
    print("🛑 Stopping services...")
    c.run("docker compose down")

@task
def logs(c: Context, service=""):
    """View logs for services"""
    if service:
        c.run(f"docker compose logs -f {service}")
    else:
        c.run("docker compose logs -f")

@task
def restart(c: Context):
    """Restart all services"""
    print("🔄 Restarting services...")
    c.run("docker compose restart")

@task
def test_db(c: Context):
    """Test database connection"""
    print("🔍 Testing database connection...")
    
    try:
        # This would test the database connection
        # For now, just check if we can import our models
        from app.models.database import engine
        from sqlalchemy import text
        
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("✅ Database connection successful!")
            
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        raise
