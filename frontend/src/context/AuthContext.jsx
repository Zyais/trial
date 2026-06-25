import { createContext, useContext, useEffect, useState } from "react";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const empId = localStorage.getItem("empId");
    const name = localStorage.getItem("name");
    const email = localStorage.getItem("email");
    return empId ? { empId, name, email } : null;
  });

  useEffect(() => {
    if (user) {
      localStorage.setItem("empId", user.empId);
      localStorage.setItem("name", user.name || "");
      localStorage.setItem("email", user.email || "");
    }
  }, [user]);

  const login = (token, employee) => {
    localStorage.setItem("token", token);
    setUser({
      empId: employee.emp_id,
      name: employee.name,
      email: employee.email,
      designation: employee.designation,
      department: employee.department,
    });
  };

  const logout = () => {
    localStorage.clear();
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
