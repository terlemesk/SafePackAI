import { supabase } from "@/integrations/supabase/client";
import { ProductData, GeneratedContent } from "@/components/ProductUploadAgent";

export interface SaveProductParams {
  productData: ProductData;
  generatedContent: GeneratedContent;
  imageUrl?: string;
}

export async function saveProductToDatabase({
  productData,
  generatedContent,
  imageUrl,
}: SaveProductParams) {
  const { data: { user } } = await supabase.auth.getUser();
  
  if (!user) {
    throw new Error('User must be authenticated to save products');
  }

  const { data, error } = await supabase
    .from('products')
    .insert({
      user_id: user.id,
      name: productData.name,
      sku: productData.sku,
      price: parseFloat(productData.price),
      included_items: productData.includedItems,
      audience: productData.audience,
      certifications: productData.certifications || null,
      notes: productData.notes || null,
      description: generatedContent.longDescription,
      features: generatedContent.shortDescription,
      benefits: generatedContent.complianceNotes || null,
      seo_title: generatedContent.seoTitle,
      seo_description: generatedContent.metaDescription,
      seo_keywords: generatedContent.tags,
      image_url: imageUrl || null,
      image_prompt: generatedContent.imagePrompt || null,
    })
    .select()
    .single();

  if (error) {
    throw error;
  }

  return data;
}

export async function syncProductToCSCart(productId: string) {
  const { data: product, error: fetchError } = await supabase
    .from('products')
    .select('*')
    .eq('id', productId)
    .single();

  if (fetchError) {
    throw fetchError;
  }

  const { data, error } = await supabase.functions.invoke('sync-to-cscart', {
    body: {
      productData: {
        productId: product.id,
        name: product.name,
        sku: product.sku,
        price: product.price,
        description: product.description,
        features: product.features,
        seoTitle: product.seo_title,
        seoDescription: product.seo_description,
        seoKeywords: product.seo_keywords,
        imageUrl: product.image_url,
      }
    }
  });

  if (error) {
    throw error;
  }

  // Update product with CS-Cart info
  if (data?.csCartProductId) {
    await supabase
      .from('products')
      .update({
        cs_cart_id: data.csCartProductId,
        cs_cart_status: 'synced',
      })
      .eq('id', productId);
  }

  return data;
}
