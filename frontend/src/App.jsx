import React, { useState, useEffect, useCallback } from 'react';

// URL base da API Flask
const API_BASE_URL = 'http://127.0.0.1:5000/api/game';

// --- API FUNCTIONS (frontend/api/gameApi.js logic) ---
const fetchState = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/state`);
    if (response.status === 404) return null; // Não inicializado
    if (!response.ok) throw new Error('Erro ao buscar estado do jogo');
    return await response.json();
  } catch (error) {
    console.error("Erro na API:", error);
    return { error: error.message };
  }
};

const initializeGame = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/initialize`, { method: 'POST' });
    if (!response.ok) throw new Error('Erro ao inicializar o jogo');
    return await response.json();
  } catch (error) {
    console.error("Erro na API:", error);
    return { error: error.message };
  }
};

const advanceTurn = async (optionIndex) => {
  try {
    const response = await fetch(`${API_BASE_URL}/turn`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ option_index: optionIndex })
    });
    if (!response.ok) throw new Error('Erro ao avançar o turno');
    return await response.json();
  } catch (error) {
    console.error("Erro na API:", error);
    return { error: error.message };
  }
};


// --- REACT COMPONENTS (frontend/src/components/*.jsx logic) ---

// Componente para a Barra de Status da Nação
const StatusBars = ({ status }) => (
  <div className="space-y-2">
    {Object.entries(status).map(([key, value]) => {
      const label = key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
      const width = parseFloat(value) * 100;
      const color = width > 70 ? 'bg-green-500' : width > 40 ? 'bg-yellow-500' : 'bg-red-500';

      return (
        <div key={key}>
          <div className="flex justify-between text-sm font-medium">
            <span className="text-gray-200">{label}</span>
            <span className="text-white font-mono">{value}</span>
          </div>
          <div className="w-full bg-gray-700 rounded-full h-2.5">
            <div className={`h-2.5 rounded-full ${color}`} style={{ width: `${width}%` }}></div>
          </div>
        </div>
      );
    })}
  </div>
);

// Componente para o Painel da Corte (Facções)
const CourtPanel = ({ faccoes, imperador }) => (
  <div className="bg-gray-800 p-4 rounded-xl shadow-lg border border-yellow-700/50">
    <h2 className="text-xl font-bold text-yellow-400 mb-4 border-b border-gray-700 pb-2">A Corte Imperial</h2>
    <div className="flex flex-col space-y-4">
      {/* Imperador */}
      <div className="bg-gray-700 p-3 rounded-lg flex items-center space-x-3">
        <span className="text-4xl" role="img" aria-label="Crown">👑</span>
        <div>
          <p className="text-lg text-white font-semibold">{imperador.nome}</p>
          <p className="text-sm text-yellow-300">Idade: {imperador.idade} | Estresse: {imperador.estresse}%</p>
        </div>
      </div>
      
      {/* Facções */}
      <h3 className="text-lg text-gray-300 pt-2 border-t border-gray-700">Facções Políticas:</h3>
      <div className="space-y-2 max-h-40 overflow-y-auto pr-2">
        {faccoes.map(f => (
          <div key={f.codigo} className="flex justify-between items-center bg-gray-900/50 p-2 rounded-lg">
            <div className="text-sm">
              <p className="text-white font-medium">{f.nome} ({f.codigo})</p>
              <p className="text-xs text-gray-400">{f.ideologia}</p>
            </div>
            <span className={`px-3 py-1 text-sm font-bold rounded-full ${f.lealdade > 70 ? 'bg-green-600' : f.lealdade < 40 ? 'bg-red-600' : 'bg-yellow-600'} text-white`}>
              {f.lealdade}%
            </span>
          </div>
        ))}
      </div>
    </div>
  </div>
);

// Componente para a Questão (Issue) e Opções
const DecisionModal = ({ issue, onDecisionTaken, isProcessing }) => {
  if (!issue) return <p className="text-center text-white">Nenhuma Questão Ativa. O Império está em paz... por enquanto.</p>;

  const handleDecision = (index) => {
    onDecisionTaken(index);
  };

  return (
    <div className="bg-gray-800 p-6 rounded-xl shadow-2xl border border-yellow-500">
      <h2 className="text-2xl font-bold text-yellow-400 mb-3 border-b border-gray-700 pb-2">📜 Questão de Estado (Turno Decisivo)</h2>
      <h3 className="text-xl text-white font-semibold mb-2">{issue.titulo}</h3>
      <p className="text-gray-300 mb-6">{issue.descricao}</p>

      <div className="space-y-4">
        {issue.opcoes.map((option, index) => (
          <button
            key={index}
            onClick={() => handleDecision(index)}
            disabled={isProcessing}
            className={`w-full text-left p-4 rounded-lg transition duration-300 ease-in-out 
              ${isProcessing ? 'bg-gray-600 cursor-not-allowed' : 'bg-yellow-700 hover:bg-yellow-600 text-white font-semibold shadow-md hover:shadow-lg'}
            `}
          >
            {isProcessing ? 'Processando...' : `[Opção ${String.fromCharCode(65 + index)}] ${option.texto}`}
            <p className="text-xs mt-1 text-yellow-200/80">Impacto (parcial): {JSON.stringify(option.impacto).slice(0, 80)}...</p>
          </button>
        ))}
      </div>
    </div>
  );
};


// --- MAIN APP COMPONENT ---
const App = () => {
  const [gameState, setGameState] = useState(null);
  const [loading, setLoading] = useState(true);
  const [isProcessing, setIsProcessing] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState(null);

  const loadState = useCallback(async () => {
    setLoading(true);
    const state = await fetchState();
    if (state && !state.error) {
      setGameState(state);
      setMessage(`Bem-vindo, Imperador ${state.imperador.nome}. Turno: ${state.turno}`);
    } else if (!state) {
      setMessage("Jogo não inicializado. Clique em 'Iniciar Novo Império'.");
    } else {
      setError(`Erro na API: ${state.error}`);
    }
    setLoading(false);
  }, []);

  useEffect(() => {
    loadState();
  }, [loadState]);

  const handleInitialize = async () => {
    setIsProcessing(true);
    const result = await initializeGame();
    if (result.error) {
      setError(result.error);
    } else {
      setMessage(result.message);
      await loadState();
    }
    setIsProcessing(false);
  };

  const handleAdvanceTurn = async (optionIndex) => {
    setIsProcessing(true);
    setError(null);
    const result = await advanceTurn(optionIndex);
    
    if (result.error) {
        setError(result.error);
    } else {
        setMessage(result.message);
        await loadState();
        if (result.critical_event) {
             alert(result.message); // Usar alert aqui para eventos críticos é aceitável na simulação
        }
    }
    setIsProcessing(false);
  };

  if (error) return <div className="p-8 bg-red-900 text-white min-h-screen">Erro Fatal: {error}. Verifique o console do Flask.</div>;

  return (
    <div className="min-h-screen bg-gray-900 text-white font-sans p-4 sm:p-8">
      <script src="https://cdn.tailwindcss.com"></script>
      <div className="max-w-7xl mx-auto">
        <h1 className="text-4xl sm:text-5xl font-extrabold text-yellow-500 mb-6 border-b-4 border-yellow-600/50 pb-2">
          BENVIK: Ascensão e Sangue 👑
        </h1>

        <p className="text-lg mb-6 text-gray-300">{message}</p>

        {loading ? (
          <div className="text-center text-xl p-10">Carregando Estado Imperial...</div>
        ) : !gameState ? (
          <button
            onClick={handleInitialize}
            disabled={isProcessing}
            className="w-full bg-green-600 hover:bg-green-700 text-white font-bold py-3 px-6 rounded-xl shadow-lg transition duration-300"
          >
            {isProcessing ? 'Iniciando...' : 'Iniciar Novo Império (Imperador Nai Sotnas I)'}
          </button>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            {/* Coluna 1: Estado da Nação */}
            <div className="lg:col-span-1 space-y-6">
              <div className="bg-gray-800 p-4 rounded-xl shadow-lg border border-gray-700">
                <h2 className="text-xl font-bold text-yellow-400 mb-4 border-b border-gray-700 pb-2">Finanças e Legado</h2>
                <div className="space-y-3 text-lg">
                    <p className="font-semibold text-white">Tesouro (Benbeniens): <span className="font-mono text-green-400">{gameState.tesouro_benbeniens}</span></p>
                    <p className="font-semibold text-white">Renome Dinástico: <span className="font-mono text-yellow-400">{gameState.renome_dinastico}</span></p>
                    <p className="font-semibold text-white">Turno Atual (Ano): <span className="font-mono text-blue-400">{gameState.turno}</span></p>
                </div>
              </div>
              <div className="bg-gray-800 p-4 rounded-xl shadow-lg border border-gray-700">
                <h2 className="text-xl font-bold text-yellow-400 mb-4 border-b border-gray-700 pb-2">Status da Nação</h2>
                <StatusBars status={gameState.status_nacao} />
              </div>
              
            </div>

            {/* Coluna 2: Decisão (Issue) */}
            <div className="lg:col-span-1">
              <DecisionModal
                issue={gameState.current_issue}
                onDecisionTaken={handleAdvanceTurn}
                isProcessing={isProcessing}
              />
            </div>

            {/* Coluna 3: A Corte Imperial */}
            <div className="lg:col-span-1">
              <CourtPanel 
                faccoes={gameState.faccoes}
                imperador={gameState.imperador}
              />
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default App;