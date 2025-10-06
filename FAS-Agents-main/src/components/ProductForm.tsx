import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { ProductData } from "./ProductUploadAgent";
import { Package, ArrowRight, Sparkles } from "lucide-react";

interface ProductFormProps {
  onSubmit: (data: ProductData) => void;
}

export const ProductForm = ({ onSubmit }: ProductFormProps) => {
  const [formData, setFormData] = useState<ProductData>({
    name: "",
    sku: "",
    price: "",
    includedItems: "",
    audience: "",
    certifications: "",
    notes: "",
    language: "greek",
    imageMode: "generate",
    imageStyle: "white",
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit(formData);
  };

  const audienceOptions = [
    { value: "hotels", label: "Ξενοδοχεία" },
    { value: "schools", label: "Σχολεία" },
    { value: "hikers", label: "Πεζοπόροι/Εξερευνητές" },
    { value: "military", label: "Στρατιωτικοί" },
    { value: "medical", label: "Ιατρικό Προσωπικό" },
    { value: "general", label: "Γενικό Κοινό" },
  ];

  const imageStyleOptions = [
    { value: "white", label: "Λευκό Φόντο (Επαγγελματικό)" },
    { value: "lifestyle", label: "Lifestyle (Σε Χρήση)" },
    { value: "instructional", label: "Εκπαιδευτικό (Οδηγίες)" },
  ];

  return (
    <div className="firstaid-card">
      <div className="flex items-center gap-4 mb-10">
        <div className="p-4 bg-primary/10 rounded-lg">
          <Package className="h-8 w-8 text-primary" />
        </div>
        <div>
          <h2 className="text-3xl font-bold text-foreground">Στοιχεία Προϊόντος</h2>
          <p className="text-lg text-muted-foreground mt-1">Εισάγετε τα βασικά στοιχεία του προϊόντος σας</p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-10">
        {/* Basic Information */}
        <div className="space-y-8">
          <h3 className="text-xl font-semibold text-foreground border-b border-border pb-3">Βασικές Πληροφορίες</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div className="space-y-4">
              <Label htmlFor="name" className="text-lg font-medium text-foreground">
                Όνομα Προϊόντος *
              </Label>
              <Input
                id="name"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                placeholder="π.χ. Combat Tourniquet Gen 7"
                required
                className="h-14 text-base border-2 border-border bg-background focus:border-primary transition-colors"
              />
            </div>

            <div className="space-y-4">
              <Label htmlFor="sku" className="text-lg font-medium text-foreground">
                Κωδικός Προϊόντος (SKU) *
              </Label>
              <Input
                id="sku"
                value={formData.sku}
                onChange={(e) => setFormData({ ...formData, sku: e.target.value })}
                placeholder="π.χ. CR-007703-01-032"
                required
                className="h-14 text-base border-2 border-border bg-background focus:border-primary transition-colors"
              />
            </div>
          </div>

          <div className="space-y-4">
            <Label htmlFor="price" className="text-lg font-medium text-foreground">
              Τιμή (€) *
            </Label>
            <Input
              id="price"
              type="number"
              step="0.01"
              min="0"
              value={formData.price}
              onChange={(e) => setFormData({ ...formData, price: e.target.value })}
              placeholder="π.χ. 29.99"
              required
              className="h-14 text-base border-2 border-border bg-background focus:border-primary transition-colors"
            />
          </div>

          <div className="space-y-4">
            <Label htmlFor="includedItems" className="text-lg font-medium text-foreground">
              Περιεχόμενα Προϊόντος *
            </Label>
            <Textarea
              id="includedItems"
              value={formData.includedItems}
              onChange={(e) => setFormData({ ...formData, includedItems: e.target.value })}
              placeholder="Περιγράψτε αναλυτικά τι περιλαμβάνει το προϊόν..."
              required
              className="min-h-32 resize-none text-base border-2 border-border bg-background focus:border-primary transition-colors"
            />
          </div>
        </div>

        {/* Target Audience & Certifications */}
        <div className="space-y-8">
          <h3 className="text-xl font-semibold text-foreground border-b border-border pb-3">Στοχευμένες Πληροφορίες</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div className="space-y-4">
              <Label className="text-lg font-medium text-foreground">Κοινό-Στόχος *</Label>
              <Select 
                value={formData.audience} 
                onValueChange={(value) => setFormData({ ...formData, audience: value })}
              >
                <SelectTrigger className="h-14 text-base border-2 border-border bg-background focus:border-primary transition-colors">
                  <SelectValue placeholder="Επιλέξτε κοινό-στόχο" />
                </SelectTrigger>
                <SelectContent>
                  {audienceOptions.map((option) => (
                    <SelectItem key={option.value} value={option.value} className="text-base">
                      {option.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-4">
              <Label htmlFor="certifications" className="text-lg font-medium text-foreground">
                Πιστοποιήσεις
              </Label>
              <Input
                id="certifications"
                value={formData.certifications}
                onChange={(e) => setFormData({ ...formData, certifications: e.target.value })}
                placeholder="π.χ. CE, FDA, ISO"
                className="h-14 text-base border-2 border-border bg-background focus:border-primary transition-colors"
              />
            </div>
          </div>
        </div>

        {/* Image Settings */}
        <div className="bg-muted/30 rounded-xl p-8 space-y-8">
          <h3 className="text-xl font-semibold text-foreground flex items-center gap-3">
            <Sparkles className="h-6 w-6 text-primary" />
            Ρυθμίσεις Εικόνας AI
          </h3>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div className="space-y-4">
              <Label className="text-lg font-medium text-foreground">Τρόπος Εικόνας</Label>
              <Select 
                value={formData.imageMode} 
                onValueChange={(value: "upload" | "generate" | "skip") => 
                  setFormData({ ...formData, imageMode: value })
                }
              >
                <SelectTrigger className="h-14 text-base border-2 border-border bg-background focus:border-primary transition-colors">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="generate" className="text-base">Δημιουργία με AI</SelectItem>
                  <SelectItem value="upload" className="text-base">Ανέβασμα Δικής μου Εικόνας</SelectItem>
                  <SelectItem value="skip" className="text-base">Χωρίς Εικόνα</SelectItem>
                </SelectContent>
              </Select>
            </div>

            {formData.imageMode === "generate" && (
              <div className="space-y-4">
                <Label className="text-lg font-medium text-foreground">Στυλ Εικόνας</Label>
                <Select 
                  value={formData.imageStyle} 
                  onValueChange={(value: "white" | "lifestyle" | "instructional") => 
                    setFormData({ ...formData, imageStyle: value })
                  }
                >
                  <SelectTrigger className="h-14 text-base border-2 border-border bg-background focus:border-primary transition-colors">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {imageStyleOptions.map((option) => (
                      <SelectItem key={option.value} value={option.value} className="text-base">
                        {option.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            )}
          </div>
        </div>

        {/* Optional Notes */}
        <div className="space-y-4">
          <Label htmlFor="notes" className="text-lg font-medium text-foreground">
            Επιπλέον Σημειώσεις
          </Label>
          <Textarea
            id="notes"
            value={formData.notes}
            onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
            placeholder="Οποιαδήποτε επιπλέον πληροφορία που θέλετε να συμπεριλάβετε..."
            className="min-h-24 resize-none text-base border-2 border-border bg-background focus:border-primary transition-colors"
          />
        </div>

        {/* Submit Button */}
        <div className="flex justify-end pt-8 border-t border-border">
          <Button 
            type="submit" 
            className="firstaid-button flex items-center gap-3 text-lg px-10 py-4"
            disabled={!formData.name || !formData.sku || !formData.price || !formData.includedItems || !formData.audience}
          >
            <Sparkles className="h-6 w-6" />
            Δημιουργία Περιεχομένου AI
            <ArrowRight className="h-6 w-6" />
          </Button>
        </div>
      </form>
    </div>
  );
};