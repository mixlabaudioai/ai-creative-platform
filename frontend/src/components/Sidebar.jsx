import {
  MessageSquare,
  Box,
  TrendingUp,
  Folder,
  Brain,
  Plug,
  Settings,
} from "lucide-react";

const navigationItems = [
  { label: "Chat", icon: MessageSquare },
  { label: "Blender", icon: Box },
  { label: "Finance", icon: TrendingUp },
  { label: "Files", icon: Folder },
  { label: "Memory", icon: Brain },
  { label: "Plugins", icon: Plug },
  { label: "Settings", icon: Settings },
];

export default function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="logo" aria-label="AI Creative Platform">
        AI
      </div>

      <nav className="sidebar-nav" aria-label="Workspace navigation">
        {navigationItems.map(({ label, icon: Icon }) => (
          <button className="sidebar-button" key={label} type="button">
            <Icon aria-hidden="true" />
            <span>{label}</span>
            <span aria-hidden="true" />
          </button>
        ))}
      </nav>
    </aside>
  );
}
