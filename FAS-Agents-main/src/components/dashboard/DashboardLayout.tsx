import { ReactNode } from "react";
import { User } from "@supabase/supabase-js";
import DashboardSidebar from "./DashboardSidebar";

interface DashboardLayoutProps {
  children: ReactNode;
  user: User;
  onSignOut: () => void;
}

const DashboardLayout = ({ children, user, onSignOut }: DashboardLayoutProps) => {
  return (
    <div className="min-h-screen bg-background flex w-full">
      <DashboardSidebar user={user} onSignOut={onSignOut} />
      <main className="flex-1 overflow-auto">
        {children}
      </main>
    </div>
  );
};

export default DashboardLayout;