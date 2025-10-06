import { useState, useEffect } from "react";
import { ProductData, GeneratedContent } from "./ProductUploadAgent";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import { supabase } from "@/integrations/supabase/client";
import { useToast } from "@/hooks/use-toast";
import { Edit, Check, Eye, Tag, Globe, FileText, Sparkles, Loader2 } from "lucide-react";

interface ContentPreviewProps {
  productData: ProductData;
  generatedContent: GeneratedContent | null;
  onContentGenerated: (content: GeneratedContent) => void;
  onApprove: () => void;
  onEdit: () => void;
}

export const ContentPreview = ({ 
  productData, 
  generatedContent, 
  onContentGenerated, 
  onApprove, 
  onEdit 
}: ContentPreviewProps) => {
  const { toast } = useToast();
  const [isGenerating, setIsGenerating] = useState(false);

  useEffect(() => {
    if (!generatedContent) {
      generateContent();
    }
  }, []);

  const generateContent = async () => {
    setIsGenerating(true);
    try {
      const { data, error } = await supabase.functions.invoke('generate-product-content', {
        body: { productData }
      });

      if (error) throw error;
      if (!data?.content) throw new Error('No content received from AI');

      onContentGenerated(data.content);
      
      toast({
        title: "Περιεχόμενο Δημιουργήθηκε!",
        description: "Το AI δημιούργησε επιτυχώς όλο το περιεχόμενο του προϊόντος.",
      });
    } catch (error) {
      console.error('Error generating content:', error);
      toast({
        title: "Σφάλμα",
        description: "Δεν ήταν δυνατή η δημιουργία περιεχομένου.",
        variant: "destructive",
      });
    } finally {
      setIsGenerating(false);
    }
  };

  if (isGenerating) {
    return (
      <div className="firstaid-card text-center">
        <div className="py-16 space-y-8">
          <div className="flex justify-center">
            <div className="p-6 bg-primary/10 rounded-xl">
              <Sparkles className="h-12 w-12 text-primary animate-pulse" />
            </div>
          </div>
          <div className="space-y-4">
            <h3 className="text-2xl font-bold text-foreground">Δημιουργία Περιεχομένου...</h3>
            <p className="text-lg text-muted-foreground max-w-md mx-auto">
              Η τεχνητή νοημοσύνη δημιουργεί προσαρμοσμένο περιεχόμενο για το προϊόν σας.
            </p>
          </div>
          <div className="flex justify-center items-center gap-2">
            <Loader2 className="h-6 w-6 animate-spin text-primary" />
            <span className="text-base text-muted-foreground">Παρακαλώ περιμένετε...</span>
          </div>
        </div>
      </div>
    );
  }

  if (!generatedContent) return null;

  return (
    <div className="firstaid-card">
      <div className="flex items-center justify-between mb-10">
        <div className="flex items-center gap-4">
          <div className="p-4 bg-primary/10 rounded-lg">
            <Eye className="h-8 w-8 text-primary" />
          </div>
          <div>
            <h2 className="text-3xl font-bold text-foreground">Προεπισκόπηση Περιεχομένου</h2>
            <p className="text-lg text-muted-foreground mt-1">Ελέγξτε το περιεχόμενο που δημιουργήθηκε από την AI</p>
          </div>
        </div>
        <div className="flex gap-4">
          <Button onClick={onEdit} variant="outline" className="firstaid-button-outline">
            <Edit className="h-5 w-5 mr-2" />
            Επεξεργασία
          </Button>
          <Button onClick={onApprove} className="firstaid-button">
            <Check className="h-5 w-5 mr-2" />
            Έγκριση
          </Button>
        </div>
      </div>

      {/* Product Overview */}
      <div className="bg-muted/30 rounded-xl p-6 mb-10">
        <h3 className="text-xl font-semibold text-foreground mb-6">Βασικά Στοιχεία</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-base">
          <div><span className="font-medium">Όνομα:</span> {productData.name}</div>
          <div><span className="font-medium">SKU:</span> {productData.sku}</div>
          <div><span className="font-medium">Κοινό:</span> {productData.audience}</div>
          <div><span className="font-medium">Εικόνα:</span> {productData.imageMode}</div>
        </div>
      </div>

      {/* Generated Content */}
      <div className="space-y-10">
        {/* Title Section */}
        <div className="space-y-6">
          <div className="flex items-center gap-3">
            <FileText className="h-6 w-6 text-primary" />
            <h3 className="text-xl font-semibold text-foreground">Τίτλος & Περιγραφές</h3>
          </div>
          <div className="space-y-6">
            <div>
              <label className="text-base font-medium text-muted-foreground">Τίτλος Προϊόντος</label>
              <p className="text-xl font-semibold text-foreground mt-2">{generatedContent.title}</p>
            </div>
            <div>
              <label className="text-base font-medium text-muted-foreground">Σύντομη Περιγραφή</label>
              <p className="text-lg text-foreground mt-2 leading-relaxed">{generatedContent.shortDescription}</p>
            </div>
            <div>
              <label className="text-base font-medium text-muted-foreground">Αναλυτική Περιγραφή</label>
              <div className="text-base text-foreground mt-2 whitespace-pre-line leading-relaxed bg-muted/30 rounded-lg p-6">
                {generatedContent.longDescription}
              </div>
            </div>
          </div>
        </div>

        <Separator />

        {/* SEO Section */}
        <div className="space-y-6">
          <div className="flex items-center gap-3">
            <Globe className="h-6 w-6 text-primary" />
            <h3 className="text-xl font-semibold text-foreground">SEO & Μετάδεδομένα</h3>
          </div>
          <div className="space-y-6">
            <div>
              <label className="text-base font-medium text-muted-foreground">SEO Τίτλος</label>
              <p className="text-base text-foreground mt-2 bg-muted/30 rounded-lg p-4">{generatedContent.seoTitle}</p>
            </div>
            <div>
              <label className="text-base font-medium text-muted-foreground">Meta Περιγραφή</label>
              <p className="text-base text-foreground mt-2 bg-muted/30 rounded-lg p-4">{generatedContent.metaDescription}</p>
            </div>
            <div>
              <label className="text-base font-medium text-muted-foreground">Κατηγορία</label>
              <div className="mt-2">
                <Badge variant="secondary" className="text-base px-4 py-2">{generatedContent.category}</Badge>
              </div>
            </div>
          </div>
        </div>

        <Separator />

        {/* Tags Section */}
        <div className="space-y-6">
          <div className="flex items-center gap-3">
            <Tag className="h-6 w-6 text-primary" />
            <h3 className="text-xl font-semibold text-foreground">Ετικέτες</h3>
          </div>
          <div className="flex flex-wrap gap-3">
            {generatedContent.tags.split(',').map((tag, index) => (
              <Badge key={index} variant="outline" className="text-base px-4 py-2">
                {tag.trim()}
              </Badge>
            ))}
          </div>
        </div>

        {/* Compliance Notes */}
        {generatedContent.complianceNotes && (
          <>
            <Separator />
            <div className="space-y-6">
              <h3 className="text-xl font-semibold text-foreground">Σημειώσεις Συμμόρφωσης</h3>
              <div className="bg-success/10 border border-success/20 rounded-lg p-6">
                <p className="text-success text-base leading-relaxed">{generatedContent.complianceNotes}</p>
              </div>
            </div>
          </>
        )}

        {/* Image Prompt */}
        {generatedContent.imagePrompt && (
          <>
            <Separator />
            <div className="space-y-6">
              <h3 className="text-xl font-semibold text-foreground">AI Image Prompt</h3>
              <div className="bg-muted/50 rounded-lg p-6">
                <p className="text-base text-muted-foreground">{generatedContent.imagePrompt}</p>
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
};