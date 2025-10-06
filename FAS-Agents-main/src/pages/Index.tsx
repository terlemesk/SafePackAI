import { useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { ArrowRight, Package, MessageSquare } from "lucide-react";

const Index = () => {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="bg-white border-b border-border shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-primary rounded-sm flex items-center justify-center">
                <span className="text-white font-bold text-xl">+</span>
              </div>
              <div>
                <h1 className="text-3xl font-bold text-foreground">FirstAid</h1>
                <p className="text-sm text-muted-foreground">Agent Management Platform</p>
              </div>
            </div>
            <Button
              onClick={() => navigate("/auth")}
              className="bg-primary hover:bg-primary/90"
            >
              Σύνδεση
            </Button>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="text-center mb-16">
          <h2 className="text-5xl font-bold text-foreground mb-4">
            Διαχειριστείτε τους AI Agents σας
          </h2>
          <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
            Αυτοματοποιήστε τη δημιουργία προϊόντων και την εξυπηρέτηση πελατών με έξυπνα AI agents
          </p>
        </div>

        <div className="grid md:grid-cols-2 gap-8 max-w-4xl mx-auto">
          <div className="bg-white rounded-lg p-8 border border-border shadow-sm hover:shadow-lg transition-shadow">
            <div className="w-16 h-16 bg-primary rounded-lg flex items-center justify-center mb-4">
              <Package className="h-8 w-8 text-white" />
            </div>
            <h3 className="text-2xl font-bold text-foreground mb-3">
              Product Upload Agent
            </h3>
            <p className="text-muted-foreground mb-6">
              Δημιουργήστε προϊόντα αυτόματα με AI-generated περιγραφές, χαρακτηριστικά και εικόνες
            </p>
            <ul className="space-y-2 text-sm text-muted-foreground mb-6">
              <li>✓ Αυτόματες περιγραφές προϊόντων</li>
              <li>✓ SEO-optimized περιεχόμενο</li>
              <li>✓ AI-generated εικόνες</li>
              <li>✓ Άμεση δημοσίευση στο CS-Cart</li>
            </ul>
          </div>

          <div className="bg-white rounded-lg p-8 border border-border shadow-sm hover:shadow-lg transition-shadow">
            <div className="w-16 h-16 bg-secondary rounded-lg flex items-center justify-center mb-4">
              <MessageSquare className="h-8 w-8 text-white" />
            </div>
            <h3 className="text-2xl font-bold text-foreground mb-3">
              SafePackAI Chatbot
            </h3>
            <p className="text-muted-foreground mb-6">
              Έξυπνος βοηθός για ερωτήσεις ασφάλειας και πρώτων βοηθειών
            </p>
            <ul className="space-y-2 text-sm text-muted-foreground mb-6">
              <li>✓ Απαντήσεις για νομοθεσία ασφάλειας</li>
              <li>✓ Συμβουλές πρώτων βοηθειών</li>
              <li>✓ Προτάσεις εξοπλισμού</li>
              <li>✓ 24/7 διαθεσιμότητα</li>
            </ul>
          </div>
        </div>

        <div className="text-center mt-12">
          <Button
            onClick={() => navigate("/auth")}
            size="lg"
            className="bg-primary hover:bg-primary/90 text-lg px-8"
          >
            Ξεκινήστε Τώρα
            <ArrowRight className="ml-2 h-5 w-5" />
          </Button>
        </div>
      </main>
    </div>
  );
};

export default Index;