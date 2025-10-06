import { serve } from "https://deno.land/std@0.168.0/http/server.ts";

const corsHeaders = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
};

serve(async (req) => {
  // Handle CORS preflight requests
  if (req.method === 'OPTIONS') {
    return new Response(null, { headers: corsHeaders });
  }

  try {
    const { productData } = await req.json();
    const LOVABLE_API_KEY = Deno.env.get('LOVABLE_API_KEY');
    
    if (!LOVABLE_API_KEY) {
      throw new Error('LOVABLE_API_KEY is not configured');
    }

    // Create the Greek content generation prompt
    const prompt = `Είσαι ένας εξειδικευμένος δημιουργός περιεχομένου για ιατρικά προϊόντα στην Ελλάδα.

Χρησιμοποιώντας τα παρακάτω στοιχεία, δημιούργησε καθαρό, νομικά συμμορφωμένο, SEO-βελτιστοποιημένο περιεχόμενο στα ελληνικά με τα ακόλουθα αποτελέσματα:

ΣΤΟΙΧΕΙΑ ΠΡΟΙΟΝΤΟΣ:
- Όνομα: ${productData.name}
- Κωδικός: ${productData.sku}
- Περιεχόμενα: ${productData.includedItems}
- Κοινό: ${productData.audience}
- Πιστοποιήσεις: ${productData.certifications || 'Δεν αναφέρθηκαν'}
- Σημειώσεις: ${productData.notes || 'Καμία'}
- Γλώσσα: ${productData.language}

ΑΠΑΙΤΗΣΕΙΣ:
1. Χρησιμοποίησε επίσημα ελληνικά, κατάλληλο τόνο για το προϊόν
2. Δομημένη παρουσίαση με bullets όπου χρειάζεται
3. Έμφαση στη σαφήνεια, χρησιμότητα και συμμόρφωση
4. Αν το κοινό είναι ξενοδοχεία, αναφέρου στον ελληνικό νόμο ΦΕΚ όπου κατάλληλο
5. Αν δεν δίνονται πιστοποιήσεις, μην αναφέρεις σημειώσεις συμμόρφωσης

ΜΟΡΦΗ ΑΠΟΚΡΙΣΗΣ (JSON):
{
  "title": "Σύντομος, SEO-φιλικός τίτλος προϊόντος",
  "shortDescription": "Σύντομη περιγραφή 1-2 προτάσεις",
  "longDescription": "Αναλυτική περιγραφή με χαρακτηριστικά και οφέλη",
  "seoTitle": "SEO τίτλος <60 χαρακτήρες",
  "metaDescription": "Meta περιγραφή <160 χαρακτήρες",
  "tags": "λέξεις-κλειδιά χωρισμένες με κόμμα",
  "category": "προτεινόμενη κατηγορία (1-2 max)",
  "imagePrompt": "περιγραφή εικόνας αν χρειάζεται γενιά",
  "complianceNotes": "σημειώσεις νομικής συμμόρφωσης αν υπάρχουν πιστοποιήσεις"
}

Απάντησε ΜΟΝΟ με το JSON, χωρίς επιπλέον κείμενο.`;

    const response = await fetch('https://ai.gateway.lovable.dev/v1/chat/completions', {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${LOVABLE_API_KEY}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        model: 'google/gemini-2.5-flash',
        messages: [
          { role: 'user', content: prompt }
        ],
        temperature: 0.7,
      }),
    });

    if (!response.ok) {
      if (response.status === 429) {
        return new Response(
          JSON.stringify({ error: 'Rate limit exceeded. Please try again later.' }),
          { status: 429, headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
        );
      }
      if (response.status === 402) {
        return new Response(
          JSON.stringify({ error: 'Payment required. Please add credits to your Lovable AI workspace.' }),
          { status: 402, headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
        );
      }
      const errorText = await response.text();
      console.error('AI gateway error:', response.status, errorText);
      throw new Error(`AI gateway error: ${response.status}`);
    }

    const data = await response.json();
    const content = data.choices[0].message.content;

    // Try to parse the JSON response
    let generatedContent;
    try {
      // Clean the response - sometimes AI includes markdown code blocks
      const cleanContent = content.replace(/```json\n?/g, '').replace(/```\n?/g, '').trim();
      generatedContent = JSON.parse(cleanContent);
    } catch (parseError) {
      console.error('Failed to parse AI response:', content);
      throw new Error('Failed to parse AI response as JSON');
    }

    // Add image prompt if generating images
    if (productData.imageMode === 'generate') {
      const imageStylePrompts: Record<string, string> = {
        white: 'professional product photography on clean white background, studio lighting, medical grade',
        lifestyle: 'in use by medical professional, realistic setting, professional environment',
        instructional: 'educational diagram style, clear labeling, step-by-step visual guide'
      };
      
      const baseImagePrompt = `${productData.name} - ${generatedContent.shortDescription}`;
      generatedContent.imagePrompt = `${baseImagePrompt}, ${imageStylePrompts[productData.imageStyle] || imageStylePrompts.white}, high quality, detailed`;
    }

    console.log('Generated content successfully:', generatedContent);

    return new Response(
      JSON.stringify({ content: generatedContent }),
      { headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
    );

  } catch (error) {
    console.error('Error in generate-product-content function:', error);
    return new Response(
      JSON.stringify({ error: error instanceof Error ? error.message : 'Unknown error' }),
      { status: 500, headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
    );
  }
});