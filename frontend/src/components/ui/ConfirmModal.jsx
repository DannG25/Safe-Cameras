function ConfirmModal({ open, title, message, onConfirm, onCancel, darkMode }) {
  if (!open) return null;

  return (
    <div
      style={{
        position: "fixed",
        top: 0,
        left: 0,
        width: "100vw",
        height: "100vh",
        background: "rgba(0,0,0,0.5)",
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        zIndex: 9999,
      }}
      onClick={onCancel}
    >
      <div
        style={{
          background: darkMode ? "#1e293b" : "#ffffff",
          borderRadius: "12px",
          padding: "28px",
          width: "360px",
          maxWidth: "90vw",
          boxShadow: "0 20px 60px rgba(0,0,0,0.3)",
        }}
        onClick={(e) => e.stopPropagation()}
      >
        <h3
          style={{
            margin: "0 0 12px",
            fontSize: "1.2rem",
            fontWeight: 600,
            color: darkMode ? "#f1f5f9" : "#0f172a",
          }}
        >
          {title}
        </h3>
        <p
          style={{
            margin: "0 0 24px",
            fontSize: "0.95rem",
            color: darkMode ? "#94a3b8" : "#475569",
          }}
        >
          {message}
        </p>
        <div style={{ display: "flex", gap: "12px", justifyContent: "flex-end" }}>
          <button
            onClick={onCancel}
            style={{
              padding: "10px 20px",
              background: darkMode ? "#334155" : "#e2e8f0",
              border: "none",
              borderRadius: "8px",
              color: darkMode ? "#e2e8f0" : "#334155",
              fontWeight: 600,
              cursor: "pointer",
            }}
          >
            Cancelar
          </button>
          <button
            onClick={onConfirm}
            style={{
              padding: "10px 20px",
              background: "#ef4444",
              border: "none",
              borderRadius: "8px",
              color: "white",
              fontWeight: 600,
              cursor: "pointer",
            }}
          >
            {title === "Confirmar cierre de sesión" ? "Cerrar sesión" : "Confirmar"}
          </button>
        </div>
      </div>
    </div>
  );
}

export default ConfirmModal;
