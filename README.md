# tourism-backend
# 🏔️ JharkhandGuide - Multilingual Tourism Chatbot

A FastAPI-based multilingual tourism chatbot for Jharkhand state, India. Supports 8+ languages including Hindi, English, Nagpuri/Sadri, Khortha, Kurukh, Mundari, Santali, Ho, and Hinglish.

## ✨ Features

- 🌍 **Multilingual Support** - Detects and responds in user's language
- 🗣️ **Natural Conversations** - Supports code-switching (Hinglish)
- 🏔️ **Tourism Expertise** - Jharkhand-specific travel information
- 🎨 **Beautiful Web Interface** - Modern, responsive chat UI
- ⚡ **Fast Responses** - Powered by Google Gemini AI
- 💾 **MongoDB Integration** - Scalable data storage
- 🔒 **Safety First** - Responsible tourism guidance

## 🚀 Quick Setup

### Prerequisites
- Python 3.8+
- Google Gemini API key ([Get one free](https://makersuite.google.com/app/apikey))

### ⚡ One-Click Setup

**For Linux/Mac:**
```bash
./setup.sh
```

**For Windows:**
```cmd
setup.bat
```

**Manual Setup:**
1. **Clone/Download** the project
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment:**
   ```bash
   cp .env.example .env
   ```
   
4. **Add your API key** to `.env` file:
   ```bash
   GEMINI_API_KEY=your_actual_gemini_api_key_here
   ```

5. **Start the server:**
   ```bash
   python start_with_frontend.py
   ```

6. **Open your browser** - It will automatically open to `http://localhost:8000`

## 🎯 That's it! Start chatting in any language!

## 💬 Test Examples

Try these in the chat interface:

**Hindi:**
- `Hundru Falls ke baare mein bataiye`
- `Jharkhand mein kya famous hai?`

**English:**
- `Tell me about Betla National Park`
- `Plan a 2-day Jharkhand trip`

**Hinglish:**
- `Ranchi mein weekend plan karna hai yaar`
- `Kya Jharkhand mein adventure sports hai?`

## 🛠️ Manual Start (Alternative)

If you prefer manual setup:

```bash
# Start API server only
python start.py

# Then open: http://localhost:8000
```

## 📋 API Endpoints

- `GET /` - Web interface
- `POST /chat/` - Chat with the bot
- `POST /session/create` - Create chat session
- `GET /health/` - Health check
- `GET /docs` - API documentation

## 🔧 Configuration

### MongoDB (Optional)
By default uses MongoDB Atlas. To use local MongoDB:
```bash
MONGODB_URL="mongodb://localhost:27017/jharkhand_guide"
```

### API Limits
- Free Gemini API: 50 requests/day
- For production: Upgrade to paid tier

## � Project Structure

```
jharkhand-guide/
├── app/                    # FastAPI backend
│   ├── api/               # API routes
│   ├── services/          # Business logic
│   ├── models/            # Data models
│   └── core/              # Configuration
├── frontend/              # Web interface
│   └── index.html         # Chat UI
├── .env                   # Environment variables
├── requirements.txt       # Dependencies
└── start_with_frontend.py # One-click startup
```

## 🌟 What Makes It Special

- **True Multilingual** - Not just translation, but natural language understanding
- **Cultural Awareness** - Respects tribal customs and restricted areas
- **Local Expertise** - Acts like a knowledgeable local guide
- **Safety Focused** - Provides official contacts and permits info
- **Modern Tech Stack** - FastAPI + MongoDB + Gemini AI

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details.

## � Troubleshooting

**Quota Exceeded Error?**
- Get a new Gemini API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
- Free tier gives 50 requests/day

**Server Won't Start?**
- Check if port 8000 is available
- Ensure all dependencies are installed: `pip install -r requirements.txt`

**Chat Not Responding?**
- Verify your Gemini API key in `.env` file
- Check browser console for errors

---

Made with ❤️ for Jharkhand Tourism

## API Endpoints

- `POST /chat` - Chat with the tourism assistant
- `POST /kb/ingest` - Ingest new tourism content
- `POST /session` - Create/manage chat sessions
- `POST /feedback` - Submit user feedback
- `GET /health` - Health check

## Development

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
pytest

# Run linting
flake8 app/

# Format code
black app/
```

## Project Structure

```
jharkhand-guide/
├── app/
│   ├── api/          # API endpoints
│   ├── core/         # Configuration and utilities
│   ├── models/       # Data models
│   ├── services/     # Business logic
│   └── main.py       # FastAPI application
├── data/             # Data storage
├── scripts/          # Utility scripts
├── tests/            # Test files
└── requirements.txt  # Dependencies
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details.
