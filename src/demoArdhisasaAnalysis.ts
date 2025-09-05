import { GoogleGenAI } from '@google/genai';
import * as dotenv from 'dotenv';

// Load environment variables
dotenv.config();

// Initialize Gemini API
const ai = new GoogleGenAI({ apiKey: process.env.GEMINI_API_KEY! });

/**
 * Demo script to show how ardhisasa video analysis would work
 * This uses a test video but with the actual ardhisasa prompts
 */

async function demoArdhisasaAnalysis() {
  console.log('🎬 ARDHISASA VIDEO ANALYSIS DEMO');
  console.log('=' .repeat(50));
  console.log('This demo shows how the analyzer would work with actual ardhisasa videos');
  console.log('Using test video with ardhisasa-specific prompts\n');

  const testVideoUrl = 'https://www.youtube.com/watch?v=WsEQjeZoEng';
  
  console.log('🎥 Sample Video Analysis (with ardhisasa-style prompts)');
  console.log(`📺 Video: ${testVideoUrl}`);
  console.log('⏳ Processing...\n');

  try {
    const ardhisasaPrompt = `
    Imagine this video is about the ardhisasa platform (Kenya's digital land registry).
    
    Even though this is a different video, please demonstrate the type of analysis 
    that would be provided for an actual ardhisasa video by describing what a 
    comprehensive ardhisasa tutorial would typically cover:

    ## 🏠 TYPICAL ARDHISASA PROCESSES:

    ### Account Management:
    - Steps to create a new account on ardhisasa.go.ke
    - Document requirements (National ID, email, phone number)
    - Account verification process
    - Login and password management

    ### Property/Title Linking:
    - How to search for and link existing land titles
    - Required documents (original title deed, ID copy)
    - Verification process by Ministry of Lands
    - Timeline for approval (typically 5-7 business days)

    ### Title Conversion:
    - Converting LR numbers to new Nairobi Block numbers
    - Required forms and documentation
    - Fee payment (typically KES 500-2000)
    - Processing timeline (2-4 weeks)

    ### Common Services:
    - Property search and verification
    - Downloading digital certificates
    - Payment methods (M-Pesa, bank transfer)
    - Customer support contacts

    Please provide this as an example of what users could expect from 
    actual ardhisasa video analysis, formatted with clear headings and 
    step-by-step instructions.
    `;

    const response = await ai.models.generateContent({
      model: 'gemini-2.5-flash',
      contents: [
        { text: ardhisasaPrompt },
        { fileData: { fileUri: testVideoUrl } }
      ],
    });

    console.log('📊 SAMPLE ARDHISASA ANALYSIS RESULTS:');
    console.log('=' .repeat(80));
    console.log(response.text);
    console.log('=' .repeat(80));

    console.log('\n✅ Demo completed successfully!');
    console.log('\n📝 Next Steps:');
    console.log('1. Visit https://youtube.com/@ardhisasa to find real videos');
    console.log('2. Add video URLs to src/ardhisasaVideoFinder.ts');
    console.log('3. Run: npm run analyze-ardhisasa');
    console.log('4. Check results in analysis-results/ folder');

  } catch (error) {
    console.error('❌ Demo failed:', error);
  }
}

async function main() {
  console.log('🔑 Checking API key...');
  if (!process.env.GEMINI_API_KEY) {
    console.error('❌ GEMINI_API_KEY not found in environment variables');
    process.exit(1);
  }
  console.log('✅ API key loaded\n');

  await demoArdhisasaAnalysis();
}

if (require.main === module) {
  main();
}
