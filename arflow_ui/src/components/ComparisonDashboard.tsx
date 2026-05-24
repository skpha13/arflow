import { useState } from "react";

import { ArimaFitPanel } from "./ArimaFitPanel";
import { AutoArimaFitPanel } from "./AutoArimaFitPanel";
import { PredictionsPanel } from "./PredictionsPanel";

export function ComparisonDashboard() {
  const [arimaFitted, setArimaFitted] = useState(false);
  const [autoArimaFitted, setAutoArimaFitted] = useState(false);

  return (
    <section className="panel">
      <header className="panel__header">
        <div>
          <h2 className="panel__title">Model Comparison</h2>
          <p className="panel__subtitle">
            Fit ARIMA and Auto-ARIMA side by side, then compare their forecasts
            against the held-out ground truth.
          </p>
        </div>
      </header>

      <div className="grid grid--three">
        <ArimaFitPanel onFitted={() => setArimaFitted(true)} />
        <AutoArimaFitPanel onFitted={() => setAutoArimaFitted(true)} />
        <PredictionsPanel
          arimaFitted={arimaFitted}
          autoArimaFitted={autoArimaFitted}
        />
      </div>
    </section>
  );
}
