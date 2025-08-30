# 🤖 AI Agent Project

A comprehensive, production-ready AI agent system built with FastAPI, LangChain, and modern Python practices.

## 🚀 Features

- **Multiple Agent Types**: Conversational, Task-oriented, and Autonomous agents
- **Web Interface**: Beautiful, responsive web UI for agent interactions
- **API Endpoints**: RESTful API for programmatic access
- **Memory Management**: Persistent conversation and task history
- **Multi-Modal Support**: Text, image, and document processing capabilities
- **Scalable Architecture**: Built with async/await and microservices patterns
- **Database Integration**: PostgreSQL with SQLAlchemy ORM
- **Task Queue**: Celery for background task processing
- **Monitoring**: Built-in logging and performance metrics

## 🏗️ Architecture

```
ai_agent_project/
├── app/                    # Main application package
│   ├── agents/            # Agent implementations
│   ├── api/               # FastAPI routes and endpoints
│   ├── core/              # Core configuration and utilities
│   ├── models/            # Database models and schemas
│   ├── services/          # Business logic services
│   └── templates/         # HTML templates for web UI
├── tests/                 # Test suite
├── alembic/               # Database migrations
├── docker/                # Docker configuration
└── scripts/               # Utility scripts
```

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd ai_agent_project
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and configuration
   ```

5. **Initialize database**
   ```bash
   alembic upgrade head
   ```

6. **Run the application**
   ```bash
   uvicorn app.main:app --reload
   ```

## 🔧 Configuration

Create a `.env` file with the following variables:

```env
# API Keys
OPENAI_API_KEY=your_openai_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key

# Database
DATABASE_URL=postgresql://user:password@localhost/ai_agents

# Redis
REDIS_URL=redis://localhost:6379

# Security
SECRET_KEY=your_secret_key
```

## 🚀 Usage

### Web Interface
Visit `http://localhost:8000` to access the web interface.

### API Endpoints
- `POST /api/agents/conversational` - Start a conversation
- `POST /api/agents/task` - Execute a task
- `GET /api/agents/history` - Get conversation history
- `POST /api/agents/upload` - Upload documents for processing

### Python Client
```python
from app.services.agent_service import AgentService

agent = AgentService()
response = await agent.process_message("Hello, how can you help me?")
print(response)
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_agents.py
```

## 🐳 Docker

```bash
# Build and run with Docker Compose
docker-compose up --build

# Run individual services
docker-compose up app
docker-compose up redis
docker-compose up postgres
```

## 📚 Documentation

- [API Documentation](http://localhost:8000/docs) - Interactive API docs
- [Agent Types](./docs/agents.md) - Detailed agent documentation
- [Architecture Guide](./docs/architecture.md) - System architecture overview

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- Create an issue for bugs or feature requests
- Check the documentation for common questions
- Join our community discussions

---

**Happy coding with AI agents! 🤖✨**
