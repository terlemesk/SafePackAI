import { Package, MessageSquare, TrendingUp } from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { useNavigate } from "react-router-dom";

const DashboardHome = () => {
  const navigate = useNavigate();

  const agents = [
    {
      title: "Product Upload Agent",
      description: "Δημιουργήστε προϊόντα με AI-generated περιγραφές και εικόνες",
      icon: Package,
      path: "/product-agent",
      color: "bg-primary",
    },
    {
      title: "SafePackAI Chatbot",
      description: "Ο έξυπνος βοηθός για ερωτήσεις ασφάλειας και πρώτων βοηθειών",
      icon: MessageSquare,
      path: "/chatbot",
      color: "bg-secondary",
    },
  ];

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-foreground mb-2">
          Καλώς ήρθατε στο FirstAid Agent Platform
        </h1>
        <p className="text-muted-foreground">
          Διαχειριστείτε τους AI agents σας για το FirstAidShop
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Συνολικά Προϊόντα
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">0</div>
            <p className="text-xs text-muted-foreground mt-1">
              Δημιουργήθηκαν με AI
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Chatbot Συνομιλίες
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">0</div>
            <p className="text-xs text-muted-foreground mt-1">
              Συνολικές συνομιλίες
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Ενεργοί Agents
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">2</div>
            <p className="text-xs text-muted-foreground mt-1">
              Product Upload & SafePackAI
            </p>
          </CardContent>
        </Card>
      </div>

      <div>
        <h2 className="text-2xl font-bold text-foreground mb-4">
          Διαθέσιμοι AI Agents
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {agents.map((agent) => (
            <Card key={agent.title} className="hover:shadow-lg transition-shadow">
              <CardHeader>
                <div className="flex items-center gap-3 mb-2">
                  <div className={`w-12 h-12 ${agent.color} rounded-lg flex items-center justify-center`}>
                    <agent.icon className="h-6 w-6 text-white" />
                  </div>
                  <div>
                    <CardTitle className="text-lg">{agent.title}</CardTitle>
                  </div>
                </div>
                <CardDescription>{agent.description}</CardDescription>
              </CardHeader>
              <CardContent>
                <Button
                  onClick={() => navigate(agent.path)}
                  className="w-full bg-primary hover:bg-primary/90"
                >
                  Άνοιγμα Agent
                </Button>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </div>
  );
};

export default DashboardHome;