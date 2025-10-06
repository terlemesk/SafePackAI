import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { supabase } from "@/integrations/supabase/client";
import { User } from "@supabase/supabase-js";
import DashboardLayout from "@/components/dashboard/DashboardLayout";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { toast } from "sonner";

const Settings = () => {
  const navigate = useNavigate();
  const [user, setUser] = useState<User | null>(null);
  const [fullName, setFullName] = useState("");
  const [loading, setLoading] = useState(false);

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
      } else {
        loadProfile(session.user.id);
      }
    });

    return () => subscription.unsubscribe();
  }, [navigate]);

  const loadProfile = async (userId: string) => {
    const { data, error } = await supabase
      .from("profiles")
      .select("full_name")
      .eq("id", userId)
      .single();

    if (data) {
      setFullName(data.full_name || "");
    }
  };

  const handleUpdateProfile = async () => {
    if (!user) return;

    setLoading(true);
    const { error } = await supabase
      .from("profiles")
      .update({ full_name: fullName })
      .eq("id", user.id);

    if (error) {
      toast.error("Σφάλμα κατά την ενημέρωση του προφίλ");
    } else {
      toast.success("Το προφίλ ενημερώθηκε επιτυχώς");
    }
    setLoading(false);
  };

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
      <div className="p-8">
        <h1 className="text-3xl font-bold text-foreground mb-8">Ρυθμίσεις</h1>

        <div className="max-w-2xl space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Προφίλ Χρήστη</CardTitle>
              <CardDescription>
                Διαχειριστείτε τις πληροφορίες του λογαριασμού σας
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label htmlFor="email">Email</Label>
                <Input
                  id="email"
                  type="email"
                  value={user.email || ""}
                  disabled
                  className="mt-1"
                />
              </div>

              <div>
                <Label htmlFor="fullName">Ονοματεπώνυμο</Label>
                <Input
                  id="fullName"
                  type="text"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  className="mt-1"
                />
              </div>

              <Button
                onClick={handleUpdateProfile}
                disabled={loading}
                className="bg-primary hover:bg-primary/90"
              >
                {loading ? "Αποθήκευση..." : "Αποθήκευση Αλλαγών"}
              </Button>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Πληροφορίες Λογαριασμού</CardTitle>
              <CardDescription>
                Λεπτομέρειες του λογαριασμού σας
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">User ID:</span>
                  <span className="font-mono text-xs">{user.id}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Ημερομηνία Δημιουργίας:</span>
                  <span>
                    {new Date(user.created_at).toLocaleDateString("el-GR")}
                  </span>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </DashboardLayout>
  );
};

export default Settings;