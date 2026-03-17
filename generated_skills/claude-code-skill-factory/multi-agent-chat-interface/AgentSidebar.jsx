/**
 * AgentSidebar.jsx
 *
 * Displays the list of available agents in a vertical sidebar.
 * Highlights the currently active agent and calls onSelectAgent when
 * the user clicks a different one.
 *
 * Props:
 *   agents       {Array}    - List of agent objects from useAgents
 *   activeAgent  {Object}   - The currently selected agent object
 *   onSelectAgent {Function} - Called with the agent object when user clicks
 *   loading      {boolean}  - Show a loading state while agents are fetching
 *
 * Styling uses plain inline styles so the component works in any project
 * without requiring a CSS file. Replace with your own CSS classes as needed.
 *
 * Example usage in App.jsx:
 *
 *   import { useAgents } from './useAgents';
 *   import AgentSidebar from './AgentSidebar';
 *   import ChatWindow from './ChatWindow';
 *
 *   function App() {
 *     const { agents, activeAgent, setActiveAgent, history, addMessage, loading } = useAgents();
 *     return (
 *       <div style={{ display: 'flex', height: '100vh' }}>
 *         <AgentSidebar
 *           agents={agents}
 *           activeAgent={activeAgent}
 *           onSelectAgent={setActiveAgent}
 *           loading={loading}
 *         />
 *         <ChatWindow
 *           activeAgent={activeAgent}
 *           history={history}
 *           onNewMessage={addMessage}
 *         />
 *       </div>
 *     );
 *   }
 */

const styles = {
  sidebar: {
    width: "220px",
    minWidth: "220px",
    background: "#1e1e2e",
    color: "#cdd6f4",
    display: "flex",
    flexDirection: "column",
    padding: "16px 0",
    gap: "4px",
    overflowY: "auto",
  },
  header: {
    fontSize: "11px",
    fontWeight: 600,
    letterSpacing: "0.08em",
    textTransform: "uppercase",
    color: "#6c7086",
    padding: "0 16px 12px",
  },
  agentButton: {
    display: "flex",
    flexDirection: "column",
    alignItems: "flex-start",
    gap: "2px",
    padding: "10px 16px",
    background: "transparent",
    border: "none",
    cursor: "pointer",
    textAlign: "left",
    width: "100%",
    borderLeft: "3px solid transparent",
    transition: "background 0.15s, border-color 0.15s",
  },
  agentButtonActive: {
    background: "#313244",
    borderLeftColor: "#cba6f7",
  },
  agentName: {
    fontSize: "14px",
    fontWeight: 500,
    color: "#cdd6f4",
  },
  agentNameActive: {
    color: "#cba6f7",
  },
  agentDescription: {
    fontSize: "12px",
    color: "#6c7086",
    lineHeight: 1.4,
  },
  loadingText: {
    padding: "16px",
    fontSize: "13px",
    color: "#6c7086",
  },
  activeBadge: {
    marginTop: "4px",
    fontSize: "10px",
    background: "#cba6f7",
    color: "#1e1e2e",
    borderRadius: "4px",
    padding: "1px 6px",
    fontWeight: 600,
    letterSpacing: "0.04em",
  },
};

export default function AgentSidebar({
  agents = [],
  activeAgent,
  onSelectAgent,
  loading = false,
}) {
  return (
    <aside style={styles.sidebar}>
      <p style={styles.header}>Agents</p>

      {loading && (
        <p style={styles.loadingText}>Loading agents...</p>
      )}

      {!loading &&
        agents.map((agent) => {
          const isActive = activeAgent?.id === agent.id;
          return (
            <button
              key={agent.id}
              style={{
                ...styles.agentButton,
                ...(isActive ? styles.agentButtonActive : {}),
              }}
              onClick={() => onSelectAgent(agent)}
              aria-pressed={isActive}
              title={agent.description}
            >
              <span
                style={{
                  ...styles.agentName,
                  ...(isActive ? styles.agentNameActive : {}),
                }}
              >
                {agent.name}
              </span>
              <span style={styles.agentDescription}>{agent.description}</span>
              {isActive && <span style={styles.activeBadge}>Active</span>}
            </button>
          );
        })}
    </aside>
  );
}
