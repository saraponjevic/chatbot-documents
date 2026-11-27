import DocumentPanel from "./components/DocumentPanel";
import "./App.css";
import Chat from "./components/Chat";


export default function App() {
  return (
    <div className="app">
      <DocumentPanel />
      <Chat />
    </div>
  );
}