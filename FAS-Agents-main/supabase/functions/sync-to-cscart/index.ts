import { serve } from "https://deno.land/std@0.168.0/http/server.ts";

const corsHeaders = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
};

interface ProductData {
  productId: string;
  name: string;
  sku: string;
  price: number;
  description: string;
  features: string;
  seoTitle: string;
  seoDescription: string;
  seoKeywords: string;
  imageUrl?: string;
  category?: string;
}

serve(async (req) => {
  // Handle CORS preflight requests
  if (req.method === 'OPTIONS') {
    return new Response(null, { headers: corsHeaders });
  }

  try {
    const { productData }: { productData: ProductData } = await req.json();

    console.log('Syncing product to CS-Cart:', productData);

    // TODO: Replace with actual CS-Cart API credentials and endpoint
    // const CS_CART_API_URL = 'YOUR_CSCART_DOMAIN/api/4.0';
    // const CS_CART_API_KEY = Deno.env.get('CSCART_API_KEY');
    // const CS_CART_EMAIL = Deno.env.get('CSCART_EMAIL');

    // Prepare CS-Cart product payload
    const csCartPayload = {
      product: productData.name,
      product_code: productData.sku,
      price: productData.price,
      full_description: productData.description,
      short_description: productData.features,
      meta_description: productData.seoDescription,
      meta_keywords: productData.seoKeywords,
      page_title: productData.seoTitle,
      // Add more CS-Cart specific fields as needed
      status: 'A', // Active
      avail_since: Math.floor(Date.now() / 1000),
      // category_ids: [], // Map categories here
      // main_pair: { // Image handling
      //   detailed: {
      //     image_path: productData.imageUrl,
      //   }
      // }
    };

    console.log('CS-Cart payload prepared:', csCartPayload);

    // TODO: Uncomment when CS-Cart API credentials are provided
    /*
    const response = await fetch(`${CS_CART_API_URL}/products`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Basic ${btoa(`${CS_CART_EMAIL}:${CS_CART_API_KEY}`)}`,
      },
      body: JSON.stringify(csCartPayload),
    });

    if (!response.ok) {
      const error = await response.text();
      throw new Error(`CS-Cart API error: ${error}`);
    }

    const result = await response.json();
    console.log('Product synced successfully:', result);

    return new Response(
      JSON.stringify({
        success: true,
        csCartProductId: result.product_id,
        message: 'Product synced to CS-Cart successfully',
      }),
      {
        headers: { ...corsHeaders, 'Content-Type': 'application/json' },
        status: 200,
      }
    );
    */

    // Temporary response until CS-Cart API is configured
    return new Response(
      JSON.stringify({
        success: true,
        message: 'CS-Cart sync prepared. Awaiting API credentials.',
        payload: csCartPayload,
      }),
      {
        headers: { ...corsHeaders, 'Content-Type': 'application/json' },
        status: 200,
      }
    );

  } catch (error) {
    console.error('Error syncing to CS-Cart:', error);
    return new Response(
      JSON.stringify({
        success: false,
        error: error instanceof Error ? error.message : 'Unknown error',
      }),
      {
        headers: { ...corsHeaders, 'Content-Type': 'application/json' },
        status: 500,
      }
    );
  }
});