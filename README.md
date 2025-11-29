# FOX Live Stream Monitor

A real-time monitoring system that continuously captures, transcribes, and summarizes live TV feeds from FOX Live Now. The system extracts audio, generates transcripts every minute, and creates AI-powered summaries (15 words max) using OpenAI's Whisper and GPT models.

## 🎯 Features

- **Live Stream Capture**: Continuously monitors FOX Live Now feed using FFmpeg
- **Audio Extraction**: Extracts audio in 60-second chunks (16 kHz mono WAV)
- **Speech-to-Text**: Transcribes audio using OpenAI Whisper API (with mock/local fallback)
- **AI Summarization**: Generates concise summaries (≤15 words) using OpenAI GPT models
- **Real-time Updates**: WebSocket-based live updates to the frontend
- **Database Storage**: SQLite database for persistent storage of all transcripts and summaries
- **Modern UI**: Clean, responsive web interface with Start/Stop controls
- **Latency Tracking**: Monitors and displays transcription and summarization latency

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

1. **Python 3.11+** - [Download Python](https://www.python.org/downloads/)
2. **FFmpeg** - [Download FFmpeg](https://ffmpeg.org/download.html)
   - **Windows**: Download from [ffmpeg.org](https://ffmpeg.org/download.html) or use [chocolatey](https://chocolatey.org/): `choco install ffmpeg`
   - **macOS**: `brew install ffmpeg`
   - **Linux**: `sudo apt-get install ffmpeg` (Ubuntu/Debian) or `sudo yum install ffmpeg` (CentOS/RHEL)
3. **Git** - [Download Git](https://git-scm.com/downloads)

### Optional (for OpenAI features)
- **OpenAI API Key** - Get one from [OpenAI Platform](https://platform.openai.com/api-keys)

## 🚀 Quick Start

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/FOX-Live-Stream-Monitor.git
cd FOX-Live-Stream-Monitor
```

### Step 2: Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the root directory:

```bash
# Copy the example file (if exists) or create new
cp .env.example .env
```

Edit `.env` and add your configuration:

```env
# OpenAI Configuration (Required for transcription/summarization)
OPENAI_API_KEY=your_openai_api_key_here

# Provider Settings (openai, local, or mock)
STT_PROVIDER=openai
LLM_PROVIDER=openai

# Optional: Custom FFmpeg binary path (if not in PATH)
# FFMPEG_BINARY=C:\ffmpeg\bin\ffmpeg.exe

# Optional: Custom stream URL
# FFMPEG_INPUT_URL=https://www.livenowfox.com/live

# Optional: Database and chunk settings
# DATABASE_URL=sqlite:///./monitor.db
# CHUNK_DIR=./audio_chunks
# CHUNK_LENGTH_SECONDS=60
```

**Note**: If you don't have an OpenAI API key, set `STT_PROVIDER=mock` and `LLM_PROVIDER=mock` to use mock data for testing.

### Step 5: Verify FFmpeg Installation

Verify FFmpeg is installed and accessible:

```bash
ffmpeg -version
```

If you get a "command not found" error:
- **Windows**: Add FFmpeg to your PATH or set `FFMPEG_BINARY` in `.env` to the full path
- **macOS/Linux**: Ensure FFmpeg is in your PATH

### Step 6: Start the Application

```bash
uvicorn backend.app.main:app --reload
```

The server will start on `http://localhost:8000`

### Step 7: Open the Web Interface

1. Open your browser and navigate to: `http://localhost:8000`
2. Click the **Start** button to begin monitoring
3. Watch as transcripts and summaries appear in real-time every minute
4. Click **Stop** to halt monitoring

## 📁 Project Structure

```
FOX-Live-Stream-Monitor/
├── backend/
│   └── app/
│       ├── core/           # Configuration and logging
│       ├── routers/        # API endpoints
│       ├── services/       # Business logic (FFmpeg, transcription, etc.)
│       ├── models.py       # Database models
│       ├── schemas.py      # Pydantic schemas
│       ├── database.py     # Database setup
│       └── main.py         # FastAPI application
├── frontend/
│   ├── index.html         # Main HTML page
│   └── static/
│       ├── app.js         # Frontend JavaScript
│       └── styles.css     # Styling
├── tests/                 # Test files
├── audio_chunks/          # Generated audio chunks (created automatically)
├── monitor.db             # SQLite database (created automatically)
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (create this)
└── README.md             # This file
```

## 🔧 Configuration

### Environment Variables

All configuration is done through environment variables or a `.env` file:

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | `None` | Your OpenAI API key (required for openai provider) |
| `STT_PROVIDER` | `openai` | Speech-to-text provider: `openai`, `local`, or `mock` |
| `LLM_PROVIDER` | `openai` | LLM provider: `openai`, `local`, or `mock` |
| `OPENAI_WHISPER_MODEL` | `whisper-1` | OpenAI Whisper model to use |
| `OPENAI_CHAT_MODEL` | `gpt-4o-mini` | OpenAI chat model for summarization |
| `FFMPEG_BINARY` | `ffmpeg` | Path to FFmpeg executable |
| `FFMPEG_INPUT_URL` | `https://www.livenowfox.com/live` | Live stream URL |
| `CHUNK_DIR` | `./audio_chunks` | Directory for audio chunks |
| `CHUNK_LENGTH_SECONDS` | `60` | Length of each audio chunk in seconds |
| `DATABASE_URL` | `sqlite:///./monitor.db` | Database connection string |
| `LOG_LEVEL` | `INFO` | Logging level (DEBUG, INFO, WARNING, ERROR) |

### Provider Modes

- **openai**: Uses OpenAI API (requires API key)
- **local**: Placeholder for local models (not fully implemented)
- **mock**: Generates mock data for testing without API costs

## 🌐 API Endpoints

### REST API

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/start` | Start monitoring the live stream |
| `POST` | `/stop` | Stop monitoring |
| `GET` | `/status` | Get current monitoring status |
| `GET` | `/records` | List all records (supports `?limit=N`) |
| `GET` | `/record/{id}` | Get a specific record by ID |
| `GET` | `/metrics` | Get latency metrics and statistics |
| `GET` | `/healthz` | Health check endpoint |

### WebSocket

| Endpoint | Description |
|----------|-------------|
| `/ws` | WebSocket connection for real-time updates |

## 🎨 Frontend Features

- **Start/Stop Controls**: Easy-to-use buttons to control monitoring
- **Status Indicator**: Visual indicator (green/red dot) showing monitoring status
- **Real-time Table**: Live updates of transcripts and summaries via WebSocket
- **Latency Display**: Shows transcription and summarization latency
- **Clock**: Current time display
- **Responsive Design**: Works on desktop and mobile devices

## 🧪 Testing

Run the test suite:

```bash
python -m pytest
```

Tests cover:
- FFmpeg command building
- Summary truncation utilities
- Storage service CRUD operations
- Monitor integration (with mocked components)

## 📊 How It Works

1. **Stream Capture**: FFmpeg continuously streams from the FOX Live Now URL
2. **Audio Segmentation**: FFmpeg segments the stream into 60-second WAV files
3. **File Detection**: Monitor service scans for new audio chunks every 2 seconds
4. **Transcription**: Each chunk is sent to OpenAI Whisper API for transcription
5. **Summarization**: Transcript is sent to OpenAI GPT for 15-word summary
6. **Storage**: Results are saved to SQLite database
7. **Broadcast**: Updates are sent to connected WebSocket clients
8. **Display**: Frontend receives and displays new records in real-time

## 🐛 Troubleshooting

### FFmpeg Not Found

**Error**: `FileNotFoundError: [WinError 2] The system cannot find the file specified`

**Solution**:
1. Install FFmpeg and add it to your PATH, OR
2. Set `FFMPEG_BINARY` in `.env` to the full path:
   ```env
   FFMPEG_BINARY=C:\ffmpeg\bin\ffmpeg.exe
   ```

### OpenAI API Errors

**Error**: API key issues or rate limits

**Solution**:
1. Verify your API key is correct in `.env`
2. Check your OpenAI account has credits
3. Use `STT_PROVIDER=mock` and `LLM_PROVIDER=mock` for testing without API

### Port Already in Use

**Error**: `Address already in use`

**Solution**: Use a different port:
```bash
uvicorn backend.app.main:app --reload --port 8001
```

### Database Locked

**Error**: Database is locked

**Solution**: Close any other processes accessing `monitor.db` or delete it to recreate

## 📝 Development

### Running in Development Mode

```bash
uvicorn backend.app.main:app --reload
```

The `--reload` flag enables auto-reload on code changes.

### Code Structure

- **Backend**: FastAPI application with async/await patterns
- **Services**: Modular services for FFmpeg, transcription, summarization, storage
- **Routers**: RESTful API endpoints and WebSocket handling
- **Frontend**: Vanilla JavaScript with WebSocket for real-time updates

## 📄 License

This project is open source and available for personal and educational use.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📞 Support

For issues and questions:
1. Check the [Troubleshooting](#-troubleshooting) section
2. Open an issue on GitHub
3. Review the code comments for implementation details

## 🎯 Future Enhancements

- [ ] Support for multiple stream sources
- [ ] Local STT/LLM providers (e.g., Whisper.cpp, Ollama)
- [ ] Export transcripts to various formats
- [ ] Advanced filtering and search
- [ ] Docker containerization
- [ ] Deployment guides for cloud platforms

---

**Made with ❤️ for real-time live stream monitoring**
