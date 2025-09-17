import {
  useVoiceAssistant,
  BarVisualizer,
  VoiceAssistantControlBar,
  useTrackTranscription,
  useLocalParticipant,
} from "@livekit/components-react";
import { Track } from "livekit-client";
import { useEffect, useState, useRef } from "react";
import "./SimpleVoiceAssistant.css";

const Message = ({ type, text, isTyping }) => {
  const initials = type === "agent" ? "TM" : "You";
  
  if (isTyping) {
    return (
      <div className={`message-wrapper ${type}`}>
        <div className={`message-avatar ${type}`}>{initials}</div>
        <div className="typing-indicator">
          <div className="typing-dot"></div>
          <div className="typing-dot"></div>
          <div className="typing-dot"></div>
        </div>
      </div>
    );
  }
  
  return (
    <div className={`message-wrapper ${type}`}>
      <div className={`message-avatar ${type}`}>
        {type === "agent" ? "TM" : initials[0]}
      </div>
      <div className={`message message-${type}`}>
        <strong>{type === "agent" ? "Tech Mahindra Agent" : "You"}</strong>
        <span className="message-text">{text}</span>
      </div>
    </div>
  );
};

const SimpleVoiceAssistant = () => {
  const { state, audioTrack, agentTranscriptions } = useVoiceAssistant();
  const localParticipant = useLocalParticipant();
  const { segments: userTranscriptions } = useTrackTranscription({
    publication: localParticipant.microphoneTrack,
    source: Track.Source.Microphone,
    participant: localParticipant.localParticipant,
  });

  const [messages, setMessages] = useState([]);
  const [isAgentTyping, setIsAgentTyping] = useState(false);
  const conversationRef = useRef(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    if (conversationRef.current) {
      conversationRef.current.scrollTop = conversationRef.current.scrollHeight;
    }
  }, [messages, isAgentTyping]);

  // Update typing indicator based on agent state
  useEffect(() => {
    setIsAgentTyping(state === "thinking");
  }, [state]);

  useEffect(() => {
    const allMessages = [
      ...(agentTranscriptions?.map((t) => ({ ...t, type: "agent" })) ?? []),
      ...(userTranscriptions?.map((t) => ({ ...t, type: "user" })) ?? []),
    ].sort((a, b) => a.firstReceivedTime - b.firstReceivedTime);
    setMessages(allMessages);
  }, [agentTranscriptions, userTranscriptions]);

  // Get connection status
  const getConnectionStatus = () => {
    switch (state) {
      case "connecting":
        return { text: "Connecting to support agent...", class: "connecting" };
      case "initializing":
        return { text: "Initializing conversation...", class: "connecting" };
      case "listening":
        return { text: "Agent is listening", class: "connected" };
      case "thinking":
        return { text: "Agent is thinking...", class: "connected" };
      case "speaking":
        return { text: "Agent is speaking", class: "connected" };
      default:
        return { text: "Ready to connect", class: "disconnected" };
    }
  };

  const connectionStatus = getConnectionStatus();

  return (
    <div className="voice-assistant-container">
      <div className="visualizer-container">
        <BarVisualizer 
          state={state} 
          barCount={15} 
          trackRef={audioTrack}
          options={{
            barWidth: 4,
            barSpacing: 2,
            barCornerRadius: 2,
            barMaxHeight: 60,
            barColor: state === "listening" ? "#2ecc71" : "#6B1F7B",
            barGlowColor: state === "listening" ? "#27ae60" : "#D4145A"
          }}
        />
        <div className={`connection-status ${connectionStatus.class}`}>
          {connectionStatus.text}
        </div>
      </div>
      <div className="control-section">
        <VoiceAssistantControlBar />
        <div className="conversation" ref={conversationRef}>
          {messages.length === 0 ? (
            <div className="empty-state">
              <div className="icon">🎧</div>
              <p><strong>Welcome to Tech Mahindra Support</strong></p>
              <p>Your conversation with our AI support agent will appear here.</p>
              <p style={{ marginTop: '1rem' }}>Click the microphone button below to start speaking.</p>
            </div>
          ) : (
            <>
              {messages.map((msg, index) => (
                <Message key={msg.id || index} type={msg.type} text={msg.text} />
              ))}
              {isAgentTyping && <Message type="agent" isTyping={true} />}
            </>
          )}
        </div>
      </div>
    </div>
  );
};

export default SimpleVoiceAssistant;