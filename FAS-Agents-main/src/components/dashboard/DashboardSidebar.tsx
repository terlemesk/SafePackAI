import { NavLink } from "react-router-dom";
import { User } from "@supabase/supabase-js";
import { LayoutDashboard, Package, MessageSquare, Settings, LogOut } from "lucide-react";
import { Button } from "@/components/ui/button";

interface DashboardSidebarProps {
  user: User;
  onSignOut: () => void;
}

const DashboardSidebar = ({ user, onSignOut }: DashboardSidebarProps) => {
  const navItems = [
    { to: "/dashboard", icon: LayoutDashboard, label: "Dashboard" },
    { to: "/product-agent", icon: Package, label: "Product Upload" },
    { to: "/chatbot", icon: MessageSquare, label: "SafePackAI" },
    { to: "/settings", icon: Settings, label: "Settings" },
  ];

  const getNavClasses = ({ isActive }: { isActive: boolean }) =>
    `flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
      isActive
        ? "bg-primary text-white"
        : "text-foreground hover:bg-muted"
    }`;

  return (
    <aside className="w-64 bg-white border-r border-border flex flex-col">
      <div className="p-6 border-b border-border">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-primary rounded-sm flex items-center justify-center">
            <span className="text-white font-bold text-xl">+</span>
          </div>
          <div>
            <h1 className="text-xl font-bold text-foreground">FirstAid</h1>
            <p className="text-xs text-muted-foreground">Agent Platform</p>
          </div>
        </div>
      </div>

      <nav className="flex-1 p-4 space-y-2">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === "/dashboard"}
            className={getNavClasses}
          >
            <item.icon className="h-5 w-5" />
            <span className="font-medium">{item.label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="p-4 border-t border-border">
        <div className="mb-3 px-2">
          <p className="text-sm font-medium text-foreground truncate">
            {user.email}
          </p>
        </div>
        <Button
          onClick={onSignOut}
          variant="outline"
          className="w-full justify-start"
        >
          <LogOut className="h-4 w-4 mr-2" />
          Αποσύνδεση
        </Button>
      </div>
    </aside>
  );
};

export default DashboardSidebar;