import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { DashboardPage } from "./components/layout/DashboardPage";
import { ProtectedRoute } from "./components/layout/ProtectedRoute";
import {
  LoginPage,
  UploadResourcesPage,
  ChatPage,
  QuestionBankPage,
  WeightagePage,
  StudyPlanPage,
} from "./pages";

export function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route
          path="/dashboard"
          element={
            <ProtectedRoute>
              <DashboardPage />
            </ProtectedRoute>
          }
        >
          <Route index element={<UploadResourcesPage />} />
          <Route path="chat" element={<ChatPage />} />
          <Route path="questions" element={<QuestionBankPage />} />
          <Route path="weightage" element={<WeightagePage />} />
          <Route path="plan" element={<StudyPlanPage />} />
        </Route>
        <Route path="/" element={<Navigate to="/login" replace />} />
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
