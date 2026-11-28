import {
  Routes,
  Route
} from "react-router-dom";

import Sidebar from "./components/sidebar";
import ErrorBoundary from "./ErrorBoundary";

import Home from "./pages/Home";
import PlanTrip from "./pages/PlanTrip";
import Explore from "./pages/Explore";
import Documents from "./pages/Documents";
import Trips from "./pages/Trips";
import Chat from "./pages/Chat";


function App() {

  return (

    <div className="app-layout">

      <Sidebar />

      <main className="main-content">

        <ErrorBoundary>

          <Routes>

            <Route
              path="/"
              element={<Home />}
            />

            <Route
              path="/plan-trip"
              element={<PlanTrip />}
            />

            <Route
              path="/explore"
              element={<Explore />}
            />

            <Route
              path="/documents"
              element={<Documents />}
            />

            <Route
              path="/trips"
              element={<Trips />}
            />

            <Route
              path="/chat"
              element={<Chat />}
            />

          </Routes>

        </ErrorBoundary>

      </main>

    </div>
  );
}


export default App;