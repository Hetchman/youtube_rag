# YouTube Video Analyzer with Google Gemini AI

A powerful TypeScript application that uses Google's Gemini AI to analyze YouTube videos and extract comprehensive information about their content. The analyzer can process any YouTube video and provide detailed insights about topics, processes, tutorials, and information presented in the videos.

## 🎯 Project Overview

This tool is designed to analyze YouTube videos from any channel or source to extract and document various information, including:

- Detailed content summaries and key topics
- Step-by-step processes and tutorials
- Important information and insights
- Technical procedures and requirements
- Educational content and explanations

## 🚀 Features

- **AI-Powered Analysis**: Uses Google Gemini 2.5 Flash model for intelligent video content analysis
- **YouTube Integration**: Direct YouTube video URL processing
- **Batch Processing**: Analyze multiple videos with rate limiting
- **Comprehensive Analysis**: Extract detailed information, topics, and insights from videos
- **Flexible Content Extraction**: Customizable prompts for different analysis needs
- **JSON Output**: Structured analysis results saved for further processing
- **RAG Pipeline Integration**: Analysis results can be processed through RAG systems
- **TypeScript Support**: Fully typed codebase for better development experience
- **Environment-based Configuration**: Secure API key management

## 📋 Prerequisites

- Node.js (v16 or higher)
- npm or yarn package manager
- Google Gemini API key

## ⚙️ Installation

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd warp_youtuber
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Set up environment variables:**
   - Copy your Gemini API key from `GEMINI_API_KEY.env` 
   - Create a `.env` file in the root directory:
   ```bash
   echo "GEMINI_API_KEY=your_actual_gemini_api_key_here" > .env
   ```

## 🔧 Configuration

### API Key Setup

The application uses Google's Gemini API. The API key is automatically detected if set as either `GEMINI_API_KEY` or `GOOGLE_API_KEY` environment variables.

**Note**: Replace `your_actual_gemini_api_key_here` with your real API key from Google AI Studio.

### Model Configuration

The application uses `gemini-2.5-flash` model by default, which provides:
- High-quality text analysis
- Multimodal capabilities (text, image, video)
- Fast processing times
- Cost-effective operation

## 🎬 Usage

### Running the Application

1. **Start the analyzer:**
   ```bash
   npm start
   # or
   npm run dev
   ```

2. **Test with sample video:**
   The application will first test with a sample video to verify everything is working correctly.

### Analyzing YouTube Videos

1. **Update video URLs:**
   Edit `src/analyzeVideos.ts` and replace the sample URLs in the `videoUrls` array with your target video URLs:

   ```typescript
   const videoUrls = [
     'https://www.youtube.com/watch?v=VIDEO_ID_1',
     'https://www.youtube.com/watch?v=VIDEO_ID_2',
     // Add more YouTube video URLs here
   ];
   ```

2. **Enable batch processing:**
   In the `main()` function, uncomment the batch processing lines:
   ```typescript
   const results = await analyzeVideos();
   console.log('\n📈 All analysis completed!', results.length, 'videos processed');
   ```

3. **Run the analysis:**
   ```bash
   npm start
   ```

### Custom Analysis

You can also analyze individual videos with custom prompts:

```typescript
const result = await analyzeVideo(
  'https://www.youtube.com/watch?v=YOUR_VIDEO_ID',
  'Extract specific information about account registration process'
);
```

## 📊 Output Format

The analyzer provides detailed analysis results including:

- **Process Identification**: Recognition of ardhisasa platform procedures
- **Step-by-Step Instructions**: Detailed breakdown of processes shown in videos
- **Requirements Documentation**: Any mentioned requirements or prerequisites
- **Error Handling**: Clear error messages for failed analyses

### Sample Output Structure

```typescript
{
  url: "https://www.youtube.com/watch?v=VIDEO_ID",
  analysis: "Comprehensive analysis of the video content including key topics, processes, and insights...",
  timestamp: "2025-01-01T12:00:00.000Z",
  // or
  error: "Error message if analysis failed"
}
```

## 🤖 RAG Pipeline Integration

This project includes a Python-based RAG (Retrieval-Augmented Generation) pipeline that processes the analysis results:

- **Document Processing**: Splits analysis results into chunks for better retrieval
- **Embeddings**: Uses Nomic embedding model for vector representations
- **Vector Database**: Stores embeddings in Chroma database
- **LLM Integration**: Uses Gemini 2.5 for answering questions
- **Web Interface**: Interactive UI for querying the analyzed content

## 🏗️ Project Structure

```
warp_youtuber/
├── src/
│   └── analyzeVideos.ts          # Main analysis logic
├── node_modules/                 # Dependencies
├── .env                         # Environment variables (create this)
├── GEMINI_API_KEY.env           # API key storage
├── googlesdk.js                 # Gemini SDK documentation/examples
├── Instructions.txt             # Project requirements
├── package.json                 # Project configuration
├── tsconfig.json               # TypeScript configuration
└── README.md                   # This file
```

## 🔍 Key Functions

### `analyzeVideo(videoUrl, customPrompt?)`
Analyzes a single YouTube video with optional custom prompt.

### `analyzeVideos()`
Batch processes multiple YouTube videos with rate limiting.

### `main()`
Main execution function that initializes the API and runs tests.

## ⚡ Rate Limiting

The application includes built-in rate limiting:
- 2-second delay between video analyses
- Prevents API quota exhaustion
- Ensures stable processing

## 🛠️ Development

### TypeScript Configuration

The project uses TypeScript with the following key settings:
- Target: ES2020
- Module: CommonJS
- Strict mode enabled
- Output directory: `./dist`

### Available Scripts

- `npm start`: Run the main analysis
- `npm run dev`: Run with ts-node in development mode
- `npm test`: Run tests (not implemented yet)

## 🚨 Troubleshooting

### Common Issues

1. **API Key Not Found**
   ```
   Error: GEMINI_API_KEY not found in environment variables
   ```
   **Solution**: Ensure `.env` file exists with correct API key

2. **Video Processing Errors**
   ```
   Error analyzing video: [specific error]
   ```
   **Solution**: Check video URL validity and internet connection

3. **Rate Limiting**
   ```
   Too many requests
   ```
   **Solution**: The app includes automatic rate limiting, but you may need to wait

### Debug Mode

To enable debug logging, you can modify the console.log statements in the code or add:
```typescript
console.log('🔑 API Key loaded:', process.env.GEMINI_API_KEY ? 'Yes ✅' : 'No ❌');
```

## 📚 API Reference

### Gemini AI Configuration

```typescript
const ai = new GoogleGenAI({ apiKey: process.env.GEMINI_API_KEY! });

const response = await ai.models.generateContent({
  model: 'gemini-2.5-flash',
  contents: [
    { text: prompt },
    { fileData: { fileUri: videoUrl } }
  ],
});
```

### YouTube URL Format

Supported YouTube URL formats:
- `https://www.youtube.com/watch?v=VIDEO_ID`
- `https://youtu.be/VIDEO_ID`

## 🔐 Security

- API keys are stored in environment variables
- No sensitive data is logged to console
- API key is loaded from secure `.env` file

## 📄 License

This project is licensed under the ISC License.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the Gemini AI documentation
3. Create an issue in the repository

## 🎯 Next Steps

### Current Features

1. ✅ **Core Video Analysis**: Comprehensive YouTube video content extraction
2. ✅ **RAG Pipeline**: Complete RAG system with Langchain, Nomic embeddings, and Chroma
3. ✅ **Web Interface**: Interactive UI for video input and content querying
4. ✅ **JSON Storage**: Structured analysis results in `analysis-results/` folder

### Potential Enhancements

1. **Advanced Analytics**: Add sentiment analysis and topic modeling
2. **Multi-language Support**: Support for videos in different languages
3. **Export Options**: Export results to PDF, CSV, or other formats
4. **Channel Monitoring**: Automatic monitoring of new videos from subscribed channels
5. **Advanced Filtering**: Filter and search videos by specific topics or keywords
6. **Real-time Processing**: Live analysis of streaming content

---

**Happy analyzing! 🎬✨**

---

## 📚 RAG Pipeline Usage

After analyzing videos, you can use the RAG pipeline to query the content:

1. **Start the web interface**: The system provides an interactive UI
2. **Upload video URLs**: Add single or multiple YouTube video URLs
3. **Query the content**: Ask questions about the analyzed videos
4. **Get AI responses**: Receive contextual answers powered by Gemini 2.5
