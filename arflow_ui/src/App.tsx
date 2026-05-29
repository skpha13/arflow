import { ComparisonDashboard } from "./components/ComparisonDashboard";
import { DurbinLevinsonDashboard } from "./components/DurbinLevinsonDashboard";
import { TimeseriesDashboard } from "./components/TimeseriesDashboard";

export function App() {
  return (
    <div className="app">
      <header className="app__header">
        <h1>arflow</h1>
        <p>Timeseries diagnostics and ARIMA model comparison.</p>
      </header>
      <main className="app__main">
        <TimeseriesDashboard />
        <ComparisonDashboard />
        <DurbinLevinsonDashboard />
      </main>
    </div>
  );
}
