import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { supabase } from "@/integrations/supabase/client";
import { User } from "@supabase/supabase-js";
import DashboardLayout from "@/components/dashboard/DashboardLayout";
import SafePackAI from "@/components/chatbot/SafePackAI";
import { toast } from "sonner";

const ChatbotPage = () => {
  const navigate = useNavigate();
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    const { data: { subscription } } = supabase.auth.onAuthStateChange((event, session) => {
      setUser(session?.user ?? null);
      if (!session) {
        navigate("/auth");
      }
    });

    supabase.auth.getSession().then(({ data: { session } }) => {
      setUser(session?.user ?? null);
      if (!session) {
        navigate("/auth");
      }
    });

    return () => subscription.unsubscribe();
  }, [navigate]);

  const handleSignOut = async () => {
    await supabase.auth.signOut();
    toast.success("Αποσυνδεθήκατε επιτυχώς");
    navigate("/auth");
  };

  if (!user) {
    return null;
  }

  return (
    <DashboardLayout user={user} onSignOut={handleSignOut}>
      <SafePackAI />
    </DashboardLayout>
  );
};

export default ChatbotPage;