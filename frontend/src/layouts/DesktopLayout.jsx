import Sidebar from "../components/Sidebar";
import Header from "../components/Header";
import ChatPanel from "../components/ChatPanel";
import ContextPanel from "../components/ContextPanel";

export default function DesktopLayout() {
  return (
    <div className="app-shell">
      <Sidebar />

      <main className="main-layout">
        <Header />
        <ChatPanel />
      </main>

      <ContextPanel />
    </div>
  );
}
