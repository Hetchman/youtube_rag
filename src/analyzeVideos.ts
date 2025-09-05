import { GoogleGenAI } from '@google/genai';
import * as dotenv from 'dotenv';
import * as fs from 'fs';
import * as path from 'path';

// Load environment variables from .env file
dotenv.config();

// Initialize Gemini API
const ai = new GoogleGenAI({ apiKey: process.env.GEMINI_API_KEY! });

// Interface for analysis results
interface AnalysisResult {
  url: string;
  analysis?: string;
  error?: string;
  timestamp: string;
}

// Interface for batch analysis results
interface BatchAnalysisResults {
  timestamp: string;
  totalVideos: number;
  results: AnalysisResult[];
}

// Function to analyze a YouTube video with comprehensive content extraction
async function analyzeVideo(videoUrl: string, customPrompt?: string) {
  try {
    console.log(`\n🎥 Analyzing video: ${videoUrl}`);
    console.log('⏳ Processing with Gemini...');

    const prompt = customPrompt || `
      Please provide a comprehensive analysis of this YouTube video. Extract and organize all the important information presented in the video including:
      
      ## 📋 Video Overview:
      1. **Video Title and Main Topic**: What is the video about?
      2. **Duration and Key Sections**: Major sections or timestamps covered
      3. **Target Audience**: Who is this video intended for?
      4. **Purpose and Objectives**: What does the video aim to achieve?
      
      ## 🎯 Content Analysis:
      1. **Key Topics and Themes**: Main subjects discussed
      2. **Step-by-Step Processes**: Any procedures, tutorials, or workflows shown
      3. **Important Information**: Facts, statistics, or crucial details mentioned
      4. **Technical Details**: Specifications, requirements, or technical information
      5. **Tips and Best Practices**: Advice or recommendations provided
      
      ## 📚 Educational Content:
      1. **Learning Objectives**: What viewers can learn
      2. **Skills or Knowledge**: What skills or knowledge are being taught
      3. **Examples and Demonstrations**: Practical examples shown
      4. **Common Mistakes**: Pitfalls or errors to avoid (if mentioned)
      
      ## 🔍 Additional Insights:
      1. **Context and Background**: Background information provided
      2. **Related Topics**: Connected subjects or references
      3. **Resources Mentioned**: Links, tools, or materials referenced
      4. **Contact Information**: Any contact details or support information
      5. **Next Steps**: Follow-up actions or recommendations
      
      ## 💡 Key Takeaways:
      1. **Main Messages**: Core messages or conclusions
      2. **Action Items**: What viewers should do after watching
      3. **Important Notes**: Critical information to remember
      
      Please provide a detailed, well-structured analysis with clear headings and bullet points. Focus on extracting actionable information and organizing it in a way that would be useful for someone who needs to reference this content later.
      
      Format your response with clear markdown headings and organized sections for easy reference and processing.
    `;

    const response = await ai.models.generateContent({
      model: 'gemini-2.5-flash',
      contents: [
        { text: prompt },
        { fileData: { fileUri: videoUrl } }
      ],
    });

    const result: AnalysisResult = {
      url: videoUrl,
      analysis: response.text,
      timestamp: new Date().toISOString()
    };
    
    return result;
  } catch (error) {
    console.error(`❌ Error analyzing video: ${error}`);
    const errorResult: AnalysisResult = {
      url: videoUrl,
      error: error instanceof Error ? error.message : String(error),
      timestamp: new Date().toISOString()
    };
    return errorResult;
  }
}

// Function to save analysis results to JSON file
async function saveAnalysisResults(results: BatchAnalysisResults) {
  try {
    const outputDir = path.join(process.cwd(), 'analysis-results');
    
    // Create directory if it doesn't exist
    if (!fs.existsSync(outputDir)) {
      fs.mkdirSync(outputDir, { recursive: true });
    }
    
    const filename = `analysis-${results.timestamp.replace(/[:.]/g, '-')}.json`;
    const filepath = path.join(outputDir, filename);
    
    fs.writeFileSync(filepath, JSON.stringify(results, null, 2), 'utf8');
    
    console.log(`\n💾 Results saved to: ${filepath}`);
    return filepath;
  } catch (error) {
    console.error('Error saving results:', error);
    throw error;
  }
}

// Function to analyze multiple videos
async function analyzeVideos(videoUrls?: string[]) {
  const defaultVideos = [
    // Add your YouTube video URLs here for batch processing
    // Examples:
    // 'https://www.youtube.com/watch?v=VIDEO_ID_1',
    // 'https://www.youtube.com/watch?v=VIDEO_ID_2',
    
    // Test video (replace with your actual videos)
    'https://www.youtube.com/watch?v=WsEQjeZoEng'
  ];
  
  const videosToProcess = videoUrls || defaultVideos;
  
  console.log('🚀 Starting YouTube Video Analysis');
  console.log(`📹 Processing ${videosToProcess.length} video(s)`);
  
  const results: AnalysisResult[] = [];
  
  for (let i = 0; i < videosToProcess.length; i++) {
    try {
      console.log(`\n📹 Processing video ${i + 1}/${videosToProcess.length}`);
      const result = await analyzeVideo(videosToProcess[i]);
      results.push(result);
      
      console.log('\n📊 ANALYSIS RESULTS:');
      console.log('='.repeat(80));
      if (result.analysis) {
        console.log(result.analysis);
      } else if (result.error) {
        console.log(`Error: ${result.error}`);
      }
      console.log('='.repeat(80));
      
      // Add delay between requests to avoid rate limiting
      if (i < videosToProcess.length - 1) {
        console.log('⏱️  Waiting 2 seconds before next video...');
        await new Promise(resolve => setTimeout(resolve, 2000));
      }
    } catch (error) {
      console.error(`Failed to analyze video ${videosToProcess[i]}: ${error}`);
      results.push({
        url: videosToProcess[i],
        error: error instanceof Error ? error.message : String(error),
        timestamp: new Date().toISOString()
      });
    }
  }
  
  // Prepare batch results
  const batchResults: BatchAnalysisResults = {
    timestamp: new Date().toISOString(),
    totalVideos: videosToProcess.length,
    results: results
  };
  
  // Save results to JSON file
  await saveAnalysisResults(batchResults);
  
  return batchResults;
}

// Main execution
async function main() {
  try {
    console.log('🔑 API Key loaded:', process.env.GEMINI_API_KEY ? 'Yes ✅' : 'No ❌');
    
    if (!process.env.GEMINI_API_KEY) {
      throw new Error('GEMINI_API_KEY not found in environment variables');
    }

    // If a URLs file exists (created by the Streamlit UI), analyze those URLs in batch
    const urlsFile = path.join(process.cwd(), 'temp_video_urls.json');
    if (fs.existsSync(urlsFile)) {
      try {
        const data = JSON.parse(fs.readFileSync(urlsFile, 'utf8'));
        const urls: string[] = Array.isArray(data?.urls) ? data.urls : [];
        if (urls.length > 0) {
          console.log(`\n📥 Found ${urls.length} URL(s) in temp_video_urls.json. Starting batch analysis...`);
          const results = await analyzeVideos(urls);
          console.log(`\n📈 All analysis completed! ${results.totalVideos} videos processed`);
          console.log('📄 Results saved to analysis-results folder');
          // Optionally remove the temp file after processing
          try { fs.unlinkSync(urlsFile); } catch (e) {}
          return;
        }
      } catch (e) {
        console.warn('⚠️ Failed to parse temp_video_urls.json. Falling back to sample test.');
      }
    }

    // Fallback: Test with a single video
    console.log('\n🧪 Testing with a sample video...');
    const testResult = await analyzeVideo(
      'https://www.youtube.com/watch?v=WsEQjeZoEng',
      'Provide a comprehensive summary of the key points and main topics covered in this video.'
    );
    
    console.log('\n📊 TEST RESULTS:');
    console.log('='.repeat(80));
    if (testResult.analysis) {
      console.log(testResult.analysis);
    } else if (testResult.error) {
      console.log(`Error: ${testResult.error}`);
    }
    console.log('='.repeat(80));
    
  } catch (error) {
    console.error('💥 Fatal error:', error);
    process.exit(1);
  }
}

// Export functions for use in other modules
export { analyzeVideo, analyzeVideos, saveAnalysisResults };

// Run the main function if this file is executed directly
if (require.main === module) {
  main();
}

