import React, { useState } from 'react';
import { 
  Database, 
  Cpu, 
  RefreshCw, 
  TrendingUp, 
  CheckCircle2, 
  AlertCircle, 
  Sliders, 
  Layers, 
  Zap, 
  BarChart, 
  GitBranch, 
  ShieldCheck,
  Play
} from 'lucide-react';
import { MLModelMetrics } from '../types';
import { LossLineChart, MetricProgressBar } from './Charts';

interface ModelRetrainingEngineProps {
  metrics: MLModelMetrics;
  onRetrainCompleted: (updatedMetrics: MLModelMetrics) => void;
}

export const ModelRetrainingEngine: React.FC<ModelRetrainingEngineProps> = ({
  metrics,
  onRetrainCompleted,
}) => {
  const [currentMetrics, setCurrentMetrics] = useState<MLModelMetrics>(metrics);
  const [isRetraining, setIsRetraining] = useState(false);
  const [retrainProgress, setRetrainProgress] = useState(0);
  const [currentEpoch, setCurrentEpoch] = useState(metrics.epochs);
  const [learningRate, setLearningRate] = useState('0.0003');
  const [batchSize, setBatchSize] = useState('64');
  const [banditEpsilon, setBanditEpsilon] = useState('0.15');
  const [retrainToast, setRetrainToast] = useState(false);

  const handleStartRetraining = () => {
    setIsRetraining(true);
    setRetrainProgress(10);

    const interval = setInterval(() => {
      setRetrainProgress((prev) => {
        if (prev >= 100) {
          clearInterval(interval);
          finishRetraining();
          return 100;
        }
        return prev + 18;
      });
    }, 400);
  };

  const finishRetraining = () => {
    setIsRetraining(false);
    const newEpochs = currentMetrics.epochs + 5;
    const newLossHistory = [
      ...currentMetrics.lossHistory,
      { epoch: newEpochs, trainLoss: 0.09, valLoss: 0.15 }
    ];

    const updated: MLModelMetrics = {
      ...currentMetrics,
      epochs: newEpochs,
      accuracy: Math.min(0.985, currentMetrics.accuracy + 0.008),
      f1Score: Math.min(0.978, currentMetrics.f1Score + 0.007),
      trainingDatasetPoints: currentMetrics.trainingDatasetPoints + 142,
      lastRetrained: 'Just now (Continuous Feedback Loop)',
      lossHistory: newLossHistory,
    };

    setCurrentMetrics(updated);
    onRetrainCompleted(updated);
    setRetrainToast(true);
    setTimeout(() => setRetrainToast(false), 4000);
  };

  return (
    <div className="space-y-6">
      {/* Toast Notification */}
      {retrainToast && (
        <div className="fixed bottom-6 right-6 z-50 p-4 rounded-xl bg-slate-900 border border-emerald-500 text-white shadow-2xl flex items-center gap-3 animate-bounce">
          <CheckCircle2 className="w-5 h-5 text-emerald-400" />
          <div className="text-xs">
            <span className="font-bold text-emerald-300">Model Retrained Successfully!</span>
            <p className="text-slate-400">
              Checkpoint CogniPhish-Adaptive compiled. New accuracy: <strong>{(currentMetrics.accuracy * 100).toFixed(1)}%</strong>
            </p>
          </div>
        </div>
      )}

      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-indigo-950/30 to-slate-900 border border-slate-800">
        <div>
          <div className="flex items-center gap-2 text-indigo-400 text-xs font-bold uppercase tracking-wider mb-1">
            <Database className="w-4 h-4" /> Feature 9: Adaptive Continual Learning Loop
          </div>
          <h2 className="text-xl font-extrabold text-white">Machine Learning Model Retraining Engine</h2>
          <p className="text-xs text-slate-400 mt-1 max-w-2xl">
            Incorporates real-world employee simulation telemetry, click timestamps, and vishing hesitation transcripts into controlled reinforcement learning updates (Contextual Bandit + Transformer).
          </p>
        </div>

        <button
          onClick={handleStartRetraining}
          disabled={isRetraining}
          className={`flex items-center gap-2 px-4 py-2.5 rounded-xl font-semibold text-xs shadow-lg transition-all shrink-0 ${
            isRetraining
              ? 'bg-slate-800 text-slate-400 cursor-not-allowed border border-slate-700'
              : 'bg-gradient-to-r from-indigo-600 to-cyan-600 hover:from-indigo-500 hover:to-cyan-500 text-white shadow-indigo-600/20'
          }`}
        >
          <RefreshCw className={`w-4 h-4 ${isRetraining ? 'animate-spin text-cyan-400' : ''}`} />
          <span>{isRetraining ? `Retraining in Progress (${retrainProgress}%)...` : 'Run Controlled Retraining Cycle'}</span>
        </button>
      </div>

      {/* Progress Bar (Visible while Retraining) */}
      {isRetraining && (
        <div className="p-4 bg-slate-900 border border-cyan-500/40 rounded-xl space-y-2">
          <div className="flex justify-between text-xs font-mono">
            <span className="text-cyan-300">Executing Gradient Descent & Weight Calibration...</span>
            <span className="text-cyan-400 font-bold">{retrainProgress}%</span>
          </div>
          <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
            <div className="h-full bg-cyan-500 rounded-full transition-all duration-300" style={{ width: `${retrainProgress}%` }} />
          </div>
        </div>
      )}

      {/* High-Level Model Metrics Grid */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
        <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl">
          <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Model Accuracy</span>
          <div className="text-xl font-bold text-white font-mono mt-1">
            {(currentMetrics.accuracy * 100).toFixed(1)}%
          </div>
          <span className="text-[10px] text-emerald-400">↑ +1.2% this week</span>
        </div>

        <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl">
          <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">F1-Score</span>
          <div className="text-xl font-bold text-cyan-400 font-mono mt-1">
            {currentMetrics.f1Score.toFixed(3)}
          </div>
          <span className="text-[10px] text-slate-400">Harmonic precision/recall</span>
        </div>

        <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl">
          <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">AUC-ROC Metric</span>
          <div className="text-xl font-bold text-indigo-400 font-mono mt-1">
            {currentMetrics.aucRoc.toFixed(3)}
          </div>
          <span className="text-[10px] text-slate-400">Discrimination index</span>
        </div>

        <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl">
          <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Trained Epochs</span>
          <div className="text-xl font-bold text-amber-400 font-mono mt-1">
            {currentMetrics.epochs}
          </div>
          <span className="text-[10px] text-slate-400">Loss convergence reached</span>
        </div>

        <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl">
          <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Telemetry Points</span>
          <div className="text-xl font-bold text-rose-400 font-mono mt-1">
            {currentMetrics.trainingDatasetPoints.toLocaleString()}
          </div>
          <span className="text-[10px] text-slate-400">Includes Kaggle corpora</span>
        </div>
      </div>

      {/* Main Grid: Loss Curve + Hyperparameter Tuner & Feature Weights */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* Left Column: Loss Convergence Curve */}
        <div className="lg:col-span-7 bg-slate-900/80 border border-slate-800 rounded-2xl p-5 shadow-xl space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-slate-800">
            <div className="flex items-center gap-2">
              <TrendingUp className="w-4 h-4 text-cyan-400" />
              <h3 className="text-xs font-bold uppercase tracking-wider text-white">
                Training & Validation Loss History (Negative Log Likelihood)
              </h3>
            </div>
            <span className="text-[10px] font-mono text-slate-400">
              Architecture: {currentMetrics.version}
            </span>
          </div>

          <LossLineChart data={currentMetrics.lossHistory} height={220} />

          <div className="p-3 bg-slate-950/70 border border-slate-800 rounded-xl text-xs space-y-1">
            <span className="font-bold text-slate-200">Continuous Drift & Overfitting Prevention</span>
            <p className="text-slate-400 text-[11px]">
              The model utilizes early stopping with a patience of 5 epochs and weight decay (0.01) to ensure the adaptive attacker does not overfit to specific departments.
            </p>
          </div>
        </div>

        {/* Right Column: Persuasion Weights & Hyperparameters */}
        <div className="lg:col-span-5 space-y-5">
          {/* Persuasion Weights */}
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5 space-y-3.5">
            <div className="flex items-center justify-between pb-2 border-b border-slate-800">
              <span className="text-xs font-bold uppercase tracking-wider text-white flex items-center gap-2">
                <BarChart className="w-4 h-4 text-amber-400" /> Learned Persuasion Tactic Weights
              </span>
              <span className="text-[10px] text-slate-500 font-mono">Thompson Sampling</span>
            </div>

            <div className="space-y-2.5">
              {currentMetrics.persuasionWeights.map((pw, idx) => (
                <div key={idx} className="space-y-1">
                  <div className="flex justify-between text-xs">
                    <span className="text-slate-300 font-medium">{pw.tactic}</span>
                    <span className="font-mono text-cyan-400 font-bold">
                      {(pw.weight * 100).toFixed(0)}% weight ({pw.effectivenessRate}% eff.)
                    </span>
                  </div>
                  <div className="w-full h-1.5 bg-slate-800 rounded-full overflow-hidden">
                    <div className="h-full bg-cyan-500 rounded-full" style={{ width: `${pw.weight * 100}%` }} />
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Hyperparameter Configuration */}
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5 space-y-3">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-400 block pb-1 border-b border-slate-800">
              Controlled Retraining Parameters
            </span>

            <div className="grid grid-cols-3 gap-2 text-xs">
              <div>
                <label className="text-slate-400 block mb-1">Learning Rate</label>
                <select
                  value={learningRate}
                  onChange={(e) => setLearningRate(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-1.5 text-white font-mono text-xs focus:outline-none focus:border-cyan-500"
                >
                  <option value="0.001">0.001</option>
                  <option value="0.0003">0.0003</option>
                  <option value="0.0001">0.0001</option>
                </select>
              </div>

              <div>
                <label className="text-slate-400 block mb-1">Batch Size</label>
                <select
                  value={batchSize}
                  onChange={(e) => setBatchSize(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-1.5 text-white font-mono text-xs focus:outline-none focus:border-cyan-500"
                >
                  <option value="32">32</option>
                  <option value="64">64</option>
                  <option value="128">128</option>
                </select>
              </div>

              <div>
                <label className="text-slate-400 block mb-1">Exploration ε</label>
                <select
                  value={banditEpsilon}
                  onChange={(e) => setBanditEpsilon(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-1.5 text-white font-mono text-xs focus:outline-none focus:border-cyan-500"
                >
                  <option value="0.10">0.10</option>
                  <option value="0.15">0.15</option>
                  <option value="0.25">0.25</option>
                </select>
              </div>
            </div>

            <div className="text-[11px] text-slate-500 mt-1">
              Last retrained checkpoint: <strong>{currentMetrics.lastRetrained}</strong>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
