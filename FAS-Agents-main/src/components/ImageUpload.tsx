import { useState, useRef } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { ProductData, GeneratedContent } from "./ProductUploadAgent";
import { supabase } from "@/integrations/supabase/client";
import { useToast } from "@/hooks/use-toast";
import { Upload, Sparkles, RefreshCw, CheckCircle, ArrowRight, Image as ImageIcon } from "lucide-react";

interface ImageUploadProps {
  productData: ProductData;
  generatedContent: GeneratedContent;
  onImageFinalized: (imageUrl: string) => void;
}

export const ImageUpload = ({ productData, generatedContent, onImageFinalized }: ImageUploadProps) => {
  const { toast } = useToast();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [currentImage, setCurrentImage] = useState<string | null>(null);
  const [isGenerating, setIsGenerating] = useState(false);
  const [isUploading, setIsUploading] = useState(false);

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setIsUploading(true);
    try {
      const { data: { user } } = await supabase.auth.getUser();
      if (!user) throw new Error('User not authenticated');

      // Upload to Supabase Storage
      const fileExt = file.name.split('.').pop();
      const fileName = `${user.id}/${Date.now()}.${fileExt}`;
      
      const { data, error } = await supabase.storage
        .from('product-images')
        .upload(fileName, file, {
          cacheControl: '3600',
          upsert: false
        });

      if (error) throw error;

      // Get public URL
      const { data: { publicUrl } } = supabase.storage
        .from('product-images')
        .getPublicUrl(fileName);

      setCurrentImage(publicUrl);

      toast({
        title: "Εικόνα Ανέβηκε!",
        description: "Η εικόνα σας ανέβηκε επιτυχώς.",
      });
    } catch (error) {
      console.error('Error uploading file:', error);
      toast({
        title: "Σφάλμα",
        description: "Δεν ήταν δυνατό το ανέβασμα της εικόνας.",
        variant: "destructive",
      });
    } finally {
      setIsUploading(false);
    }
  };

  const generateImage = async () => {
    if (!generatedContent.imagePrompt) {
      toast({
        title: "Σφάλμα",
        description: "Δεν υπάρχει prompt για δημιουργία εικόνας.",
        variant: "destructive",
      });
      return;
    }

    setIsGenerating(true);
    try {
      const { data, error } = await supabase.functions.invoke('generate-product-image', {
        body: { prompt: generatedContent.imagePrompt }
      });

      if (error) {
        throw error;
      }

      if (data?.imageUrl) {
        setCurrentImage(data.imageUrl);
        toast({
          title: "Εικόνα Δημιουργήθηκε!",
          description: "Η AI δημιούργησε επιτυχώς εικόνα για το προϊόν σας.",
        });
      }
    } catch (error) {
      console.error('Error generating image:', error);
      toast({
        title: "Σφάλμα",
        description: "Δεν ήταν δυνατή η δημιουργία εικόνας.",
        variant: "destructive",
      });
    } finally {
      setIsGenerating(false);
    }
  };

  const handleApproveImage = () => {
    if (currentImage) {
      onImageFinalized(currentImage);
      toast({
        title: "Εικόνα Εγκρίθηκε!",
        description: "Η εικόνα προστέθηκε στο προϊόν σας.",
      });
    }
  };

  const handleSkipImage = () => {
    onImageFinalized("");
  };

  return (
    <div className="firstaid-card">
      <div className="flex items-center gap-3 mb-8">
        <div className="p-3 bg-primary/10 rounded-lg">
          <ImageIcon className="h-6 w-6 text-primary" />
        </div>
        <div>
          <h2 className="text-2xl font-bold text-foreground">Εικόνα Προϊόντος</h2>
          <p className="text-muted-foreground">Ανεβάστε ή δημιουργήστε εικόνα για το προϊόν σας</p>
        </div>
      </div>
      <div className="space-y-8">
        {/* Image Display Area */}
        <div className="relative">
          {currentImage ? (
            <div className="space-y-4">
              <div className="relative group">
                <img
                  src={currentImage}
                  alt="Product preview"
                  className="w-full max-w-md mx-auto rounded-lg border shadow-soft"
                />
                <div className="absolute inset-0 bg-black/0 group-hover:bg-black/10 transition-colors rounded-lg" />
              </div>
              
              {/* Image Actions */}
              <div className="flex justify-center gap-3">
                <Button
                  variant="outline"
                  onClick={productData.imageMode === "upload" ? () => fileInputRef.current?.click() : generateImage}
                  disabled={isGenerating}
                >
                  {isGenerating ? (
                    <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                  ) : (
                    <RefreshCw className="h-4 w-4 mr-2" />
                  )}
                  {productData.imageMode === "upload" ? "Αλλαγή Εικόνας" : "Αναδημιουργία"}
                </Button>
                
                <Button onClick={handleApproveImage} className="firstaid-button">
                  <CheckCircle className="h-4 w-4 mr-2" />
                  Έγκριση Εικόνας
                </Button>
              </div>
            </div>
          ) : (
            <div className="border-2 border-dashed border-muted-foreground/25 rounded-lg p-12 text-center space-y-6">
              <div className="flex justify-center">
                <div className="p-4 bg-muted rounded-xl">
                  {productData.imageMode === "upload" ? (
                    <Upload className="h-8 w-8 text-muted-foreground" />
                  ) : (
                    <Sparkles className="h-8 w-8 text-muted-foreground" />
                  )}
                </div>
              </div>
              
              <div className="space-y-2">
                <h3 className="text-lg font-semibold">
                  {productData.imageMode === "upload" ? "Ανεβάστε Εικόνα" : "Δημιουργήστε Εικόνα με AI"}
                </h3>
                <p className="text-muted-foreground max-w-md mx-auto">
                  {productData.imageMode === "upload"
                    ? "Επιλέξτε μια εικόνα από τον υπολογιστή σας για το προϊόν"
                    : "Η AI θα δημιουργήσει μια προσαρμοσμένη εικόνα βασισμένη στο περιεχόμενο του προϊόντος"}
                </p>
                {generatedContent.imagePrompt && (
                  <div className="mt-4 p-3 bg-muted/50 rounded-lg border text-left text-sm">
                    <strong>AI Prompt:</strong> {generatedContent.imagePrompt}
                  </div>
                )}
              </div>

              <div className="flex justify-center gap-3">
                {productData.imageMode === "upload" ? (
                  <Button 
                    onClick={() => fileInputRef.current?.click()}
                    disabled={isUploading}
                    className="firstaid-button"
                  >
                    <Upload className="h-4 w-4 mr-2" />
                    {isUploading ? "Ανέβασμα..." : "Επιλογή Εικόνας"}
                  </Button>
                ) : (
                  <Button 
                    onClick={generateImage}
                    disabled={isGenerating}
                    className="firstaid-button"
                  >
                    {isGenerating ? (
                      <>
                        <Sparkles className="h-4 w-4 mr-2 animate-pulse" />
                        Δημιουργία...
                      </>
                    ) : (
                      <>
                        <Sparkles className="h-4 w-4 mr-2" />
                        Δημιουργία Εικόνας
                      </>
                    )}
                  </Button>
                )}
              </div>
            </div>
          )}
        </div>

        {/* Skip Option */}
        <div className="flex justify-center pt-6 border-t">
          <Button variant="ghost" onClick={handleSkipImage}>
            Παράλειψη Εικόνας
            <ArrowRight className="ml-2 h-4 w-4" />
          </Button>
        </div>

        {/* Hidden File Input */}
        <input
          ref={fileInputRef}
          type="file"
          accept="image/*"
          onChange={handleFileUpload}
          className="hidden"
        />
      </div>
    </div>
  );
};