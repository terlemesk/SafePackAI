import { useState } from "react";
import { ProductForm } from "./ProductForm";
import { ContentPreview } from "./ContentPreview";
import { ImageUpload } from "./ImageUpload";
import { PackageSearch, Sparkles, FileCheck, Image as ImageIcon } from "lucide-react";
import { useToast } from "@/hooks/use-toast";
import { saveProductToDatabase, syncProductToCSCart } from "@/lib/productHelpers";

export interface ProductData {
  name: string;
  sku: string;
  price: string;
  includedItems: string;
  audience: string;
  certifications?: string;
  notes?: string;
  language: string;
  imageMode: "upload" | "generate" | "skip";
  imageStyle?: "white" | "lifestyle" | "instructional";
}

export interface GeneratedContent {
  title: string;
  shortDescription: string;
  longDescription: string;
  seoTitle: string;
  metaDescription: string;
  tags: string;
  category: string;
  imagePrompt?: string;
  complianceNotes?: string;
}

type Step = "form" | "content" | "image" | "complete";

export const ProductUploadAgent = () => {
  const { toast } = useToast();
  const [currentStep, setCurrentStep] = useState<Step>("form");
  const [productData, setProductData] = useState<ProductData | null>(null);
  const [generatedContent, setGeneratedContent] = useState<GeneratedContent | null>(null);
  const [finalImageUrl, setFinalImageUrl] = useState<string>("");
  const [savedProductId, setSavedProductId] = useState<string | null>(null);
  const [isPublishing, setIsPublishing] = useState(false);

  const steps = [
    { id: "form", title: "Στοιχεία Προϊόντος", icon: PackageSearch, description: "Εισάγετε τα βασικά στοιχεία" },
    { id: "content", title: "Περιεχόμενο AI", icon: Sparkles, description: "Δημιουργία περιεχομένου" },
    { id: "image", title: "Εικόνα", icon: ImageIcon, description: "Ανέβασμα ή δημιουργία εικόνας" },
    { id: "complete", title: "Ολοκλήρωση", icon: FileCheck, description: "Τελικό αποτέλεσμα" },
  ];

  const handleFormSubmit = async (data: ProductData) => {
    setProductData(data);
    setCurrentStep("content");
  };

  const handleContentApprove = () => {
    if (productData?.imageMode === "skip") {
      setCurrentStep("complete");
    } else {
      setCurrentStep("image");
    }
  };

  const handleImageFinalized = async (imageUrl: string) => {
    setFinalImageUrl(imageUrl);
    
    // Save to database
    if (productData && generatedContent) {
      try {
        const product = await saveProductToDatabase({
          productData,
          generatedContent,
          imageUrl,
        });
        
        setSavedProductId(product.id);
        
        toast({
          title: "Αποθηκεύτηκε!",
          description: "Το προϊόν αποθηκεύτηκε επιτυχώς στη βάση δεδομένων.",
        });
      } catch (error) {
        console.error('Error saving product:', error);
        toast({
          title: "Σφάλμα",
          description: "Δεν ήταν δυνατή η αποθήκευση του προϊόντος.",
          variant: "destructive",
        });
      }
    }
    
    setCurrentStep("complete");
  };

  const handlePublishToCSCart = async () => {
    if (!savedProductId) {
      toast({
        title: "Σφάλμα",
        description: "Το προϊόν δεν έχει αποθηκευτεί ακόμα.",
        variant: "destructive",
      });
      return;
    }

    setIsPublishing(true);
    try {
      await syncProductToCSCart(savedProductId);
      
      toast({
        title: "Επιτυχία!",
        description: "Το προϊόν συγχρονίστηκε με το CS-Cart.",
      });
    } catch (error) {
      console.error('Error publishing to CS-Cart:', error);
      toast({
        title: "Σφάλμα",
        description: "Δεν ήταν δυνατός ο συγχρονισμός με το CS-Cart.",
        variant: "destructive",
      });
    } finally {
      setIsPublishing(false);
    }
  };

  return (
    <div className="w-full">
      {/* Progress Steps */}
      <div className="mb-16">
        <div className="flex items-center justify-between max-w-5xl mx-auto">
          {steps.map((step, index) => {
            const StepIcon = step.icon;
            const isActive = step.id === currentStep;
            const isCompleted = steps.findIndex(s => s.id === currentStep) > index;
            
            return (
              <div key={step.id} className="flex flex-col items-center relative">
                {/* Connector Line */}
                {index < steps.length - 1 && (
                  <div 
                    className={`absolute top-8 left-20 w-32 h-0.5 transition-colors duration-500 ${
                      isCompleted ? 'bg-primary' : 'bg-border'
                    }`} 
                  />
                )}
                
                {/* Step Circle */}
                <div 
                  className={`w-16 h-16 rounded-full flex items-center justify-center transition-all duration-500 ${
                    isActive 
                      ? 'bg-primary text-white shadow-lg scale-110' 
                      : isCompleted 
                        ? 'bg-primary text-white scale-105' 
                        : 'bg-muted text-muted-foreground'
                  }`}
                >
                  <StepIcon className="w-6 h-6" />
                </div>
                
                {/* Step Info */}
                <div className="mt-6 text-center max-w-32">
                  <p className={`text-base font-semibold ${isActive ? 'text-primary' : 'text-foreground'}`}>
                    {step.title}
                  </p>
                  <p className="text-sm text-muted-foreground mt-2 leading-relaxed">
                    {step.description}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Content Area */}
      <div className="max-w-5xl mx-auto">
        {currentStep === "form" && (
          <ProductForm onSubmit={handleFormSubmit} />
        )}
        
        {currentStep === "content" && productData && (
          <ContentPreview 
            productData={productData}
            generatedContent={generatedContent}
            onContentGenerated={setGeneratedContent}
            onApprove={handleContentApprove}
            onEdit={() => setCurrentStep("form")}
          />
        )}
        
        {currentStep === "image" && productData && generatedContent && (
          <ImageUpload
            productData={productData}
            generatedContent={generatedContent}
            onImageFinalized={handleImageFinalized}
          />
        )}
        
        {currentStep === "complete" && productData && generatedContent && (
          <div className="firstaid-card text-center">
            <div className="space-y-8">
              <div className="w-20 h-20 bg-success rounded-full flex items-center justify-center mx-auto">
                <FileCheck className="w-10 h-10 text-white" />
              </div>
              
              <div className="space-y-3">
                <h2 className="text-3xl font-bold text-foreground">Επιτυχής Ολοκλήρωση!</h2>
                <p className="text-lg text-muted-foreground max-w-md mx-auto">
                  Το προϊόν "{generatedContent.title}" είναι έτοιμο για δημοσίευση στο κατάστημά σας.
                </p>
              </div>
              
              {finalImageUrl && (
                <div className="max-w-md mx-auto">
                  <img 
                    src={finalImageUrl} 
                    alt={generatedContent.title}
                    className="w-full rounded-lg border shadow-sm"
                  />
                </div>
              )}
              
              <div className="flex gap-6 justify-center pt-6">
                <button 
                  onClick={() => window.location.reload()}
                  className="firstaid-button-outline"
                >
                  Νέο Προϊόν
                </button>
                <button 
                  onClick={handlePublishToCSCart}
                  disabled={isPublishing}
                  className="firstaid-button"
                >
                  {isPublishing ? "Συγχρονισμός..." : "Δημοσίευση στο CS-Cart"}
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};