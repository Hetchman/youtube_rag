# Railway Deployment Guide

## 🚀 Quick Deployment on Railway

### Prerequisites
- GitHub account
- Railway account (free at [railway.app](https://railway.app))
- Google Gemini API key

### Deployment Steps

1. **Connect to Railway:**
   - Go to [railway.app](https://railway.app) and sign up with GitHub
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your `youtube_rag` repository

2. **Configure Environment Variables:**
   Railway will automatically detect the project. You need to set these environment variables:
   ```
   GEMINI_API_KEY=your_actual_gemini_api_key
   LANGSMITH_API_KEY=your_langsmith_key (optional)
   NOMIC_API_KEY=your_nomic_key (optional)
   ```

3. **Deploy:**
   - Railway will automatically build and deploy using the Dockerfile
   - The app will be available at your Railway domain
   - Port 8501 is automatically configured for Streamlit

### Environment Variables Setup

In Railway dashboard:
1. Go to your project
2. Click "Variables" tab
3. Add the following variables:

| Variable | Description | Required |
|----------|-------------|----------|
| `GEMINI_API_KEY` | Your Google Gemini API key | ✅ Yes |
| `LANGSMITH_API_KEY` | LangSmith tracing (optional) | ❌ No |
| `NOMIC_API_KEY` | Nomic embeddings (optional) | ❌ No |

### Usage After Deployment

1. **Access the Web UI:** Visit your Railway app URL
2. **Add Videos:** Use the "Add Videos" section to input YouTube URLs  
3. **Process Videos:** The app will run `npm start` internally to analyze videos
4. **Query Content:** Use "Ask Questions" to interact with analyzed content

### Local Development vs Production

- **Local:** Supports both analysis (`npm start`) and UI (`npm run web-ui`)
- **Production:** Runs Streamlit UI by default, with video processing available through the web interface

### Troubleshooting

1. **Build Failures:** Check that all dependencies are in `requirements.txt` and `package.json`
2. **API Errors:** Verify your `GEMINI_API_KEY` is correctly set in Railway variables
3. **Port Issues:** Railway automatically handles port configuration

### Architecture

The deployment uses a multi-stage Docker build:
- **Stage 1:** Node.js environment for TypeScript compilation
- **Stage 2:** Python environment with Node.js for full functionality
- **Runtime:** Streamlit web interface with Node.js video processing capabilities