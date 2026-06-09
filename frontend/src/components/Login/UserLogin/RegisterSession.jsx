import { useForm } from "react-hook-form";
import { useState } from "react";
import { authApi } from "../../../api/auth.api";
import styles from "../styles/styles";

function FieldError({ message }) {
  if (!message) return null;
  return <span style={styles.errorMsg}>{message}</span>;
}

function ServerError({ message }) {
  if (!message) return null;
  return <span style={{ ...styles.errorMsg, display: "block", marginTop: 4 }}>{message}</span>;
}

function RegisterForm({ onSwitchToLogin }) {
  const { register, handleSubmit, watch, setError, formState: { errors, isSubmitting } } = useForm();
  const password = watch("password");
  const [showModal, setShowModal] = useState(false);
  const [globalError, setGlobalError] = useState("");

  const onSubmit = async (data) => {
    setGlobalError("");
    try {
      const result = await authApi.register(data);
      localStorage.setItem("access", result.tokens.access);
      localStorage.setItem("refresh", result.tokens.refresh);
      setShowModal(true);
    } catch (err) {
      const result = err.response?.data || {};
      const FIELD_NAMES = ["name", "username", "email", "phone", "password", "confirm_password"];
      let hasFieldError = false;

      for (const [key, value] of Object.entries(result)) {
        const msg = Array.isArray(value) ? value[0] : value;
        if (FIELD_NAMES.includes(key)) {
          setError(key, { type: "server", message: msg });
          hasFieldError = true;
        } else {
          setGlobalError(msg);
        }
      }

      if (!hasFieldError && !globalError) {
        setGlobalError("Ocurrió un error. Intenta de nuevo.");
      }
    }
  };

  const handleConfirm = () => {
    setShowModal(false);
    onSwitchToLogin?.();
  };

  return (
    <>
      <form onSubmit={handleSubmit(onSubmit)} style={styles.form} noValidate>
        <div style={styles.fieldGroup}>
          <input
            type="text"
            placeholder="Nombre completo"
            style={{ ...styles.input, ...(errors.name ? styles.inputError : {}) }}
            {...register("name", { required: "El nombre es obligatorio", minLength: { value: 2, message: "Mínimo 2 caracteres" } })}
          />
          <FieldError message={errors.name?.message} />
        </div>
        <div style={styles.fieldGroup}>
          <input
            type="text"
            placeholder="Nombre de usuario"
            style={{ ...styles.input, ...(errors.username ? styles.inputError : {}) }}
            {...register("username", { required: "El usuario es obligatorio", minLength: { value: 3, message: "Mínimo 3 caracteres" } })}
          />
          <FieldError message={errors.username?.message} />
        </div>
        <div style={styles.fieldGroup}>
          <input
            type="email"
            placeholder="Correo electrónico"
            autoComplete="email"
            style={{ ...styles.input, ...(errors.email ? styles.inputError : {}) }}
            {...register("email", {
              required: "El correo es obligatorio",
              pattern: { value: /^[^\s@]+@[^\s@]+\.[^\s@]+$/, message: "Correo inválido" },
            })}
          />
          <FieldError message={errors.email?.message} />
        </div>
        <div style={styles.fieldGroup}>
          <input
            type="tel"
            placeholder="Teléfono (opcional)"
            style={styles.input}
            {...register("phone")}
          />
        </div>
        <div style={styles.fieldGroup}>
          <input
            type="password"
            placeholder="Contraseña"
            autoComplete="new-password"
            style={{ ...styles.input, ...(errors.password ? styles.inputError : {}) }}
            {...register("password", {
              required: "La contraseña es obligatoria",
              minLength: { value: 6, message: "Mínimo 6 caracteres" },
            })}
          />
          <FieldError message={errors.password?.message} />
        </div>
        <div style={styles.fieldGroup}>
          <input
            type="password"
            placeholder="Confirmar contraseña"
            autoComplete="new-password"
            style={{ ...styles.input, ...(errors.confirm_password ? styles.inputError : {}) }}
            {...register("confirm_password", {
              required: "Confirma tu contraseña",
              validate: (val) => val === password || "Las contraseñas no coinciden",
            })}
          />
          <FieldError message={errors.confirm_password?.message} />
        </div>
        <ServerError message={globalError} />
        <button type="submit" style={styles.button} disabled={isSubmitting}>
          {isSubmitting ? "Registrando..." : "Crear cuenta"}
        </button>
      </form>

      {showModal && (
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
        >
          <div
            style={{
              background: "#ffffff",
              borderRadius: "12px",
              padding: "28px",
              width: "360px",
              maxWidth: "90vw",
              boxShadow: "0 20px 60px rgba(0,0,0,0.3)",
              textAlign: "center",
            }}
          >
            <h3 style={{ margin: "0 0 12px", fontSize: "1.2rem", fontWeight: 600, color: "#0f172a" }}>
              ¡Registro exitoso!
            </h3>
            <p style={{ margin: "0 0 24px", fontSize: "0.95rem", color: "#475569" }}>
              Tu cuenta ha sido creada correctamente. Ahora puedes iniciar sesión.
            </p>
            <button
              onClick={handleConfirm}
              style={{
                padding: "10px 24px",
                background: "#3b82f6",
                border: "none",
                borderRadius: "8px",
                color: "white",
                fontWeight: 600,
                cursor: "pointer",
              }}
            >
              Ir a iniciar sesión
            </button>
          </div>
        </div>
      )}
    </>
  );
}

export default RegisterForm;
