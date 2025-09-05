import { GoogleGenAI } from '@google/genai';
import * as dotenv from 'dotenv';

// Load environment variables
dotenv.config();

// Initialize Gemini API
const ai = new GoogleGenAI({ apiKey: process.env.GEMINI_API_KEY! });

/**
 * Helper function to analyze specific ardhisasa videos
 * Add your discovered video URLs here and run this script
 */

// Common ardhisasa video URLs to search for and analyze
// You can find these by visiting: https://youtube.com/@ardhisasa
// Look for videos about:
// - "How to register on ardhisasa"
// - "Linking title to ardhisasa"  
// - "Title conversion"
// - "LR number to block number"
// - "Property search"
// - "Digital title"

const ARDHISASA_VIDEO_URLS: string[] = [
  // Add real ardhisasa video URLs here as you find them
  // Example format:
  // 'https://www.youtube.com/watch?v=VIDEO_ID',
  'https://youtu.be/ijj3k0uD_Ig?si=CQfbUpPzYlfL-cGv',
  'https://youtu.be/XabR-V4mNuo?si=-6rDhavECimSh1Yd',
  'https://youtu.be/5dbIUZtnThc?si=7zId3B_fFbVSinvf',
  'https://youtu.be/ZZ3a_NE-kA0?si=t7U1v4yZ3hp5bzsx',
  'https://youtu.be/SLnDm8wdxF4?si=zh6NZvfm8k0Jcj0i',


  
  // Popular ardhisasa topics to look for:
  // - Account registration tutorials
  // - Property linking guides
  // - Title conversion processes
  // - Payment procedures
  // - Troubleshooting guides
];

interface VideoAnalysisResult {
  url: string;
  title?: string;
  analysis?: string;
  error?: string;
  timestamp: string;
}

/**
 * Analyze a single ardhisasa video with comprehensive prompts
 */
async function analyzeArdhisasaVideo(videoUrl: string): Promise<VideoAnalysisResult> {
  const timestamp = new Date().toISOString();
  
  try {
    console.log(`\n🎬 Analyzing: ${videoUrl}`);
    console.log('⏳ Processing with Gemini AI...');

    const detailedPrompt = `
    You are analyzing a video from the ardhisasa YouTube channel (Kenya's digital land registry platform). 
    Please provide a comprehensive analysis focusing on the following aspects:

    ## 📋 VIDEO OVERVIEW
    - Video title and main topic
    - Duration and key sections covered
    - Target audience (landowners, lawyers, surveyors, etc.)

    ## 🏠 ARDHISASA PLATFORM PROCESSES

    ### Account Management:
    - New user registration steps
    - Required documents for account creation
    - Verification processes
    - Login and password requirements
    - Profile management features

    ### Property/Title Linking:
    - How to link existing land titles to ardhisasa
    - Required documentation (title deeds, IDs, etc.)
    - Verification and approval process
    - Timeline for completion
    - Common issues and solutions

    ### Title Conversion (LR to Block Numbers):
    - Process for converting old LR numbers to new Nairobi Block numbers
    - Required documents and forms
    - Fees and payment methods
    - Step-by-step conversion procedure
    - Timeline and processing duration

    ### Property Search & Verification:
    - How to search for properties
    - Verification of ownership
    - Accessing property details
    - Downloading certificates/documents

    ### Payments & Fees:
    - Fee structure for different services
    - Accepted payment methods (mobile money, bank transfers, etc.)
    - How to make payments through the platform
    - Receipt generation and tracking

    ## 🛠️ TECHNICAL ASPECTS
    - System requirements and browser compatibility
    - Mobile app features and usage
    - Common technical issues and troubleshooting
    - Customer support contacts

    ## 📞 CONTACT INFORMATION
    - Help desk numbers
    - Email addresses
    - Physical office locations
    - Operating hours

    ## ⚠️ IMPORTANT NOTES
    - Legal requirements and compliance
    - Security measures and data protection
    - Common mistakes to avoid
    - Tips for successful completion

    Please structure your response with clear headings, numbered steps, and actionable information. 
    If any specific process is demonstrated, provide detailed step-by-step instructions.
    `;

    const response = await ai.models.generateContent({
      model: 'gemini-2.5-flash',
      contents: [
        { text: detailedPrompt },
        { fileData: { fileUri: videoUrl } }
      ],
    });

    const analysis = response.text;
    console.log('\n✅ Analysis completed successfully!');
    
    return {
      url: videoUrl,
      analysis,
      timestamp
    };

  } catch (error) {
    console.error(`❌ Error analyzing video: ${error}`);
    return {
      url: videoUrl,
      error: error instanceof Error ? error.message : String(error),
      timestamp
    };
  }
}

/**
 * Process multiple ardhisasa videos
 */
async function processArdhisasaVideos(): Promise<VideoAnalysisResult[]> {
  console.log('🚀 Starting Ardhisasa Video Analysis');
  console.log('📺 Channel: https://youtube.com/@ardhisasa');
  console.log('🆔 Channel ID: UCeOiPOsQnirl_rhStmXafiw');
  console.log(`📊 Videos to analyze: ${ARDHISASA_VIDEO_URLS.length}`);

  if (ARDHISASA_VIDEO_URLS.length === 0) {
    console.log('\n⚠️  No video URLs found!');
    console.log('📝 Please add ardhisasa video URLs to the ARDHISASA_VIDEO_URLS array');
    console.log('🔍 Visit https://youtube.com/@ardhisasa to find videos');
    return [];
  }

  const results: VideoAnalysisResult[] = [];

  for (let i = 0; i < ARDHISASA_VIDEO_URLS.length; i++) {
    const videoUrl = ARDHISASA_VIDEO_URLS[i];
    console.log(`\n📹 Processing video ${i + 1}/${ARDHISASA_VIDEO_URLS.length}`);
    
    const result = await analyzeArdhisasaVideo(videoUrl);
    results.push(result);

    // Rate limiting: wait between requests
    if (i < ARDHISASA_VIDEO_URLS.length - 1) {
      console.log('⏱️  Waiting 3 seconds before next video...');
      await new Promise(resolve => setTimeout(resolve, 3000));
    }
  }

  return results;
}

/**
 * Save results to a file
 */
async function saveResults(results: VideoAnalysisResult[]): Promise<void> {
  const fs = await import('fs/promises');
  const path = await import('path');
  
  const outputDir = path.join(process.cwd(), 'analysis-results');
  
  try {
    await fs.mkdir(outputDir, { recursive: true });
  } catch (error) {
    // Directory might already exist
  }

  const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
  const filename = `ardhisasa-analysis-${timestamp}.json`;
  const filepath = path.join(outputDir, filename);

  const output = {
    timestamp: new Date().toISOString(),
    channel: {
      name: 'ardhisasa',
      url: 'https://youtube.com/@ardhisasa',
      id: 'UCeOiPOsQnirl_rhStmXafiw'
    },
    totalVideos: results.length,
    results
  };

  await fs.writeFile(filepath, JSON.stringify(output, null, 2), 'utf8');
  console.log(`\n💾 Results saved to: ${filepath}`);
}

/**
 * Main execution function
 */
async function main() {
  try {
    console.log('🔑 Checking API key...');
    if (!process.env.GEMINI_API_KEY) {
      throw new Error('GEMINI_API_KEY not found in environment variables');
    }
    console.log('✅ API key loaded successfully');

    const results = await processArdhisasaVideos();
    
    if (results.length > 0) {
      console.log('\n📊 ANALYSIS SUMMARY:');
      console.log('='.repeat(60));
      
      results.forEach((result, index) => {
        console.log(`\n${index + 1}. ${result.url}`);
        if (result.error) {
          console.log(`   ❌ Error: ${result.error}`);
        } else {
          console.log(`   ✅ Analysis completed`);
          console.log(`   📄 Analysis length: ${result.analysis?.length || 0} characters`);
        }
      });

      // Save results to file
      await saveResults(results);
      
      console.log('\n🎉 All analyses completed!');
    }

  } catch (error) {
    console.error('💥 Fatal error:', error);
    process.exit(1);
  }
}

// Export functions for use in other modules
export {
  analyzeArdhisasaVideo,
  processArdhisasaVideos,
  saveResults
};

// Run if this file is executed directly
if (require.main === module) {
  main();
}
