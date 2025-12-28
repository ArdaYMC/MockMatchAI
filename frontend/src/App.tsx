import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'motion/react';
import {
  Upload,
  Cpu,
  CheckCircle2,
  AlertCircle,
  Mic,
  Send,
  FileText,
  ChevronRight,
  BarChart3,
  BookOpen,
  X,
  Loader2
} from 'lucide-react';
import {
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  ResponsiveContainer
} from 'recharts';

// UI Components
import { Button } from "./components/ui/button";
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "./components/ui/card";
import { Badge } from "./components/ui/badge";
import { Progress } from "./components/ui/progress";
import { ScrollArea } from "./components/ui/scroll-area";
import { Textarea } from "./components/ui/textarea";

// API Service
import * as api from './services/api';
import type { CVAnalysisResponse, ReportResponse, SkillScore } from './services/api';

// --- Types ---
type AppState = 'onboarding' | 'analyzing' | 'interview' | 'report';

interface Message {
  id: string;
  sender: 'ai' | 'user';
  text: string;
  timestamp: Date;
}

// --- Components ---

const Header = () => (
  <header className="fixed top-0 left-0 right-0 h-16 border-b border-white/10 bg-black/50 backdrop-blur-md z-50 flex items-center justify-between px-6">
    <div className="flex items-center gap-2">
      <div className="w-8 h-8 rounded-lg bg-indigo-600 flex items-center justify-center">
        <Cpu className="text-white w-5 h-5" />
      </div>
      <span className="font-bold text-xl tracking-tight text-white">MockMatch</span>
    </div>
    <div className="flex items-center gap-4">
      <Button variant="ghost" className="text-zinc-400 hover:text-white">Nasıl Çalışır?</Button>
      <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-purple-500 to-indigo-500 border border-white/20"></div>
    </div>
  </header>
);

interface OnboardingProps {
  onStart: (analysis: CVAnalysisResponse) => void;
}

const OnboardingStep = ({ onStart }: OnboardingProps) => {
  const [file, setFile] = useState<File | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [cvAnalysis, setCvAnalysis] = useState<CVAnalysisResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [selectedLevel, setSelectedLevel] = useState<'junior' | 'mid' | 'senior'>('mid');

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const selectedFile = e.target.files[0];
      setFile(selectedFile);
      setIsAnalyzing(true);
      setError(null);

      try {
        // Gerçek API çağrısı
        const analysis = await api.uploadCV(selectedFile);
        setCvAnalysis(analysis);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'CV yüklenirken hata oluştu');
        setFile(null);
      } finally {
        setIsAnalyzing(false);
      }
    }
  };

  const handleStart = () => {
    if (cvAnalysis) {
      onStart({ ...cvAnalysis, level: selectedLevel } as CVAnalysisResponse & { level: string });
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="max-w-4xl mx-auto pt-32 px-6"
    >
      <div className="text-center mb-12">
        <h1 className="text-5xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-white via-indigo-200 to-indigo-400 mb-4">
          Teknik Mülakatı Hack'leyin.
        </h1>
        <p className="text-zinc-400 text-lg max-w-2xl mx-auto">
          CV'nizi yükleyin, anında teknik puanınızı görün. Yapay zeka sizi kıdemli bir mühendis gibi zorlasın,
          resmi dokümantasyonlarla (RAG) cevaplarınızı doğrulayalım.
        </p>
      </div>

      {error && (
        <div className="mb-6 p-4 bg-red-500/10 border border-red-500/20 rounded-lg text-red-400 text-sm">
          <AlertCircle className="inline w-4 h-4 mr-2" />
          {error}
        </div>
      )}

      <div className="grid md:grid-cols-2 gap-6">
        {/* CV Upload Area */}
        <Card className={`bg-zinc-900/50 border-zinc-800 transition-colors relative overflow-hidden ${!file ? 'hover:border-indigo-500/50 cursor-pointer group' : ''}`}>
          {!file && <div className="absolute inset-0 bg-indigo-500/5 opacity-0 group-hover:opacity-100 transition-opacity" />}

          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-white">
              <FileText className="w-5 h-5 text-indigo-400" />
              CV Yükle
            </CardTitle>
            <CardDescription>PDF formatında özgeçmişiniz.</CardDescription>
          </CardHeader>

          <CardContent className="relative">
            {!file ? (
              <div className="flex flex-col items-center justify-center py-12 border-2 border-dashed border-zinc-800 rounded-lg mx-6 mb-6 group-hover:border-indigo-500/30 transition-colors bg-black/20">
                <input
                  type="file"
                  accept=".pdf"
                  className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10"
                  onChange={handleFileChange}
                />
                <Upload className="w-10 h-10 text-zinc-500 mb-4 group-hover:text-indigo-400 transition-colors" />
                <p className="text-sm text-zinc-400 font-medium">Sürükle bırak veya tıkla</p>
                <p className="text-xs text-zinc-600 mt-1">Maksimum 5MB (PDF)</p>
              </div>
            ) : (
              <div className="py-8 px-6 bg-indigo-500/10 border border-indigo-500/20 rounded-lg flex items-center gap-4">
                <div className="w-12 h-12 rounded-lg bg-indigo-500/20 flex items-center justify-center flex-shrink-0">
                  <FileText className="w-6 h-6 text-indigo-400" />
                </div>
                <div className="overflow-hidden">
                  <p className="text-white font-medium truncate">{file.name}</p>
                  <p className="text-xs text-indigo-300">Başarıyla yüklendi</p>
                </div>
                <Button variant="ghost" size="icon" className="ml-auto text-zinc-400 hover:text-white" onClick={() => { setFile(null); setCvAnalysis(null); api.clearSessions(); }}>
                  <X className="w-4 h-4" />
                </Button>
              </div>
            )}
          </CardContent>

          {file && cvAnalysis && (
            <CardFooter className="flex-col gap-4">
              {/* Level Selection */}
              <div className="w-full">
                <p className="text-xs text-zinc-400 mb-2">Mülakat Seviyesi:</p>
                <div className="grid grid-cols-3 gap-2">
                  {(['junior', 'mid', 'senior'] as const).map((level) => (
                    <Button
                      key={level}
                      variant={selectedLevel === level ? 'default' : 'outline'}
                      size="sm"
                      className={selectedLevel === level ? 'bg-indigo-600' : 'border-zinc-700'}
                      onClick={() => setSelectedLevel(level)}
                    >
                      {level === 'junior' ? '🟢 Junior' : level === 'mid' ? '🟡 Mid' : '🔴 Senior'}
                    </Button>
                  ))}
                </div>
              </div>

              <Button
                className="w-full bg-indigo-600 hover:bg-indigo-700 text-white"
                onClick={handleStart}
                disabled={isAnalyzing}
              >
                Simülasyonu Başlat
                <ChevronRight className="w-4 h-4 ml-2" />
              </Button>
            </CardFooter>
          )}
        </Card>

        {/* CV Scoring Area */}
        <Card className="bg-zinc-900/50 border-zinc-800 flex flex-col relative overflow-hidden">
          <div className="absolute top-0 right-0 w-64 h-64 bg-indigo-500/5 rounded-full blur-3xl -translate-y-1/2 translate-x-1/2" />

          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-white">
              <BarChart3 className="w-5 h-5 text-indigo-400" />
              CV Analizi
            </CardTitle>
            <CardDescription>Yüklediğiniz CV'nin teknik puanı.</CardDescription>
          </CardHeader>

          <CardContent className="flex-1 flex flex-col items-center justify-center p-6">
            {!file ? (
              <div className="text-center space-y-4 py-8">
                <div className="w-16 h-16 rounded-full bg-zinc-800 flex items-center justify-center mx-auto border border-zinc-700">
                  <BarChart3 className="w-8 h-8 text-zinc-600" />
                </div>
                <div>
                  <p className="text-zinc-300 font-medium">Henüz bir CV yüklenmedi</p>
                  <p className="text-xs text-zinc-500 mt-1 max-w-[200px] mx-auto">CV'nizi yüklediğinizde yapay zeka ATS uyumluluğunu ve teknik yetkinlik skorunuzu hesaplayacak.</p>
                </div>
              </div>
            ) : isAnalyzing ? (
              <div className="text-center space-y-6 py-8 w-full">
                <div className="relative w-24 h-24 mx-auto">
                  <div className="absolute inset-0 border-4 border-zinc-800 rounded-full"></div>
                  <div className="absolute inset-0 border-4 border-indigo-500 rounded-full border-t-transparent animate-spin"></div>
                  <div className="absolute inset-0 flex items-center justify-center">
                    <Cpu className="w-8 h-8 text-indigo-400 animate-pulse" />
                  </div>
                </div>
                <p className="text-zinc-400 animate-pulse">Analiz ediliyor...</p>
              </div>
            ) : cvAnalysis ? (
              <div className="w-full space-y-6">
                <div className="text-center">
                  <div className="text-5xl font-bold text-white mb-1">{cvAnalysis.score}<span className="text-xl text-zinc-500">/100</span></div>
                  <Badge className={`${cvAnalysis.score >= 70 ? 'bg-green-500/10 text-green-500 border-green-500/20' : cvAnalysis.score >= 50 ? 'bg-yellow-500/10 text-yellow-500 border-yellow-500/20' : 'bg-red-500/10 text-red-500 border-red-500/20'}`}>
                    {cvAnalysis.score >= 70 ? 'Güçlü Aday' : cvAnalysis.score >= 50 ? 'Orta Seviye' : 'Geliştirilmeli'}
                  </Badge>
                </div>

                <div className="space-y-4 w-full">
                  <div className="space-y-2">
                    <div className="flex justify-between text-xs">
                      <span className="text-zinc-400">ATS Uyumluluğu</span>
                      <span className="text-white font-medium">{cvAnalysis.ats_score}%</span>
                    </div>
                    <Progress value={cvAnalysis.ats_score} className="h-2 bg-zinc-800" />
                  </div>

                  <div className="space-y-2">
                    <div className="flex justify-between text-xs">
                      <span className="text-zinc-400">Yapısal Bütünlük</span>
                      <span className="text-white font-medium">{cvAnalysis.structure_score}%</span>
                    </div>
                    <Progress value={cvAnalysis.structure_score} className="h-2 bg-zinc-800" />
                  </div>
                </div>

                {cvAnalysis.suggestion && (
                  <div className="p-3 bg-indigo-500/10 border border-indigo-500/20 rounded text-xs text-indigo-300">
                    <span className="font-bold">Öneri:</span> {cvAnalysis.suggestion}
                  </div>
                )}

                {cvAnalysis.skills.length > 0 && (
                  <div className="flex flex-wrap gap-1">
                    {cvAnalysis.skills.slice(0, 8).map((skill, i) => (
                      <Badge key={i} variant="outline" className="text-xs border-zinc-700 text-zinc-400">
                        {skill}
                      </Badge>
                    ))}
                    {cvAnalysis.skills.length > 8 && (
                      <Badge variant="outline" className="text-xs border-zinc-700 text-zinc-500">
                        +{cvAnalysis.skills.length - 8} daha
                      </Badge>
                    )}
                  </div>
                )}
              </div>
            ) : null}
          </CardContent>
        </Card>
      </div>
    </motion.div>
  );
};

interface AnalyzingProps {
  onComplete: (firstQuestion: string) => void;
  level: string;
}

const AnalyzingStep = ({ onComplete, level }: AnalyzingProps) => {
  const [progress, setProgress] = useState(0);
  const [step, setStep] = useState(0);
  const [error, setError] = useState<string | null>(null);

  const steps = [
    "CV taranıyor...",
    "Mülakatçı konfigüre ediliyor...",
    "RAG sistemi hazırlanıyor...",
    "İlk soru oluşturuluyor...",
    "Mülakat oturumu başlatılıyor..."
  ];

  useEffect(() => {
    const startInterview = async () => {
      try {
        // Progress animasyonu
        const progressInterval = setInterval(() => {
          setProgress(old => {
            if (old >= 90) {
              clearInterval(progressInterval);
              return 90;
            }
            return old + 2;
          });
        }, 100);

        // Step animasyonu
        const stepInterval = setInterval(() => {
          setStep(old => Math.min(old + 1, steps.length - 1));
        }, 800);

        // Gerçek API çağrısı
        const response = await api.startInterview(level as 'junior' | 'mid' | 'senior');

        clearInterval(progressInterval);
        clearInterval(stepInterval);

        setProgress(100);
        setStep(steps.length - 1);

        setTimeout(() => {
          onComplete(response.first_question);
        }, 500);

      } catch (err) {
        setError(err instanceof Error ? err.message : 'Mülakat başlatılamadı');
      }
    };

    startInterview();
  }, [level, onComplete]);

  if (error) {
    return (
      <div className="h-screen flex flex-col items-center justify-center max-w-2xl mx-auto px-6">
        <div className="text-center space-y-4">
          <AlertCircle className="w-16 h-16 text-red-500 mx-auto" />
          <h2 className="text-xl font-bold text-white">Hata Oluştu</h2>
          <p className="text-zinc-400">{error}</p>
          <p className="text-zinc-500 text-sm">Ollama'nın çalıştığından emin olun: <code className="bg-zinc-800 px-2 py-1 rounded">ollama serve</code></p>
          <Button onClick={() => window.location.reload()} className="mt-4">
            Tekrar Dene
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="h-screen flex flex-col items-center justify-center max-w-2xl mx-auto px-6">
      <div className="w-full space-y-8">
        <div className="flex justify-center mb-8 relative">
          <div className="absolute inset-0 bg-indigo-500 blur-3xl opacity-20 rounded-full" />
          <Cpu className="w-24 h-24 text-white animate-pulse relative z-10" />
        </div>

        <div className="space-y-2 text-center">
          <h2 className="text-2xl font-bold text-white font-mono">{steps[step]}</h2>
          <p className="text-zinc-500">MockMatch motoru mülakat ortamını hazırlıyor</p>
        </div>

        <div className="relative h-2 bg-zinc-800 rounded-full overflow-hidden">
          <motion.div
            className="absolute top-0 left-0 h-full bg-indigo-500"
            style={{ width: `${progress}%` }}
          />
        </div>

        <div className="grid grid-cols-5 gap-2 mt-4">
          {[0, 1, 2, 3, 4].map((i) => (
            <div key={i} className={`h-1 rounded-full transition-colors duration-300 ${i <= step ? 'bg-indigo-500' : 'bg-zinc-800'}`} />
          ))}
        </div>
      </div>
    </div>
  );
};

interface InterviewRoomProps {
  firstQuestion: string;
  onFinish: () => void;
}

const InterviewRoom = ({ firstQuestion, onFinish }: InterviewRoomProps) => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      sender: 'ai',
      text: `Merhaba! CV'nizi inceledim. Mülakata başlıyoruz.\n\n**İlk Soru:**\n${firstQuestion}`,
      timestamp: new Date()
    }
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [questionCount, setQuestionCount] = useState(1);
  const [currentScore, setCurrentScore] = useState(0);

  const bottomRef = useRef<HTMLDivElement>(null);

  const handleSend = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      sender: 'user',
      text: input,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      const response = await api.sendMessage(input);

      const aiResponse: Message = {
        id: (Date.now() + 1).toString(),
        sender: 'ai',
        text: response.response,
        timestamp: new Date()
      };

      setMessages(prev => [...prev, aiResponse]);
      setQuestionCount(response.question_count);
      setCurrentScore(response.current_score || 0);

      if (response.is_complete) {
        setTimeout(onFinish, 1500);
      }
    } catch (err) {
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        sender: 'ai',
        text: `⚠️ Hata: ${err instanceof Error ? err.message : 'Mesaj gönderilemedi'}`,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (bottomRef.current) {
      bottomRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages]);

  return (
    <div className="h-screen pt-16 flex flex-col md:flex-row overflow-hidden bg-[#09090b]">
      {/* Sidebar */}
      <div className="w-full md:w-80 border-r border-zinc-800 bg-zinc-900/30 p-4 hidden md:flex flex-col gap-4">
        <div className="p-4 rounded-lg bg-indigo-500/10 border border-indigo-500/20">
          <h3 className="text-sm font-semibold text-indigo-300 mb-1">Mülakat Modu</h3>
          <p className="text-xs text-indigo-400/70">Teknik Değerlendirme</p>
        </div>

        <div className="space-y-4">
          <h4 className="text-xs font-bold text-zinc-500 uppercase tracking-wider">İstatistikler</h4>
          <div className="grid grid-cols-2 gap-4">
            <div className="p-3 bg-zinc-800/50 rounded-lg">
              <p className="text-xs text-zinc-500">Soru</p>
              <p className="text-xl font-bold text-white">{questionCount}</p>
            </div>
            <div className="p-3 bg-zinc-800/50 rounded-lg">
              <p className="text-xs text-zinc-500">Ort. Puan</p>
              <p className="text-xl font-bold text-white">{currentScore.toFixed(1)}</p>
            </div>
          </div>
        </div>

        <div className="mt-auto">
          <Button variant="destructive" className="w-full" onClick={async () => {
            await api.endInterview();
            onFinish();
          }}>
            Mülakatı Bitir
          </Button>
        </div>
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col relative">
        <ScrollArea className="flex-1 p-6">
          <div className="max-w-3xl mx-auto space-y-6 pb-20">
            {messages.map((msg) => (
              <motion.div
                key={msg.id}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                className={`flex gap-4 ${msg.sender === 'user' ? 'flex-row-reverse' : ''}`}
              >
                <div className={`w-10 h-10 rounded-full flex items-center justify-center flex-shrink-0 ${msg.sender === 'ai' ? 'bg-indigo-600' : 'bg-zinc-700'}`}>
                  {msg.sender === 'ai' ? <Cpu className="w-5 h-5 text-white" /> : <span className="font-bold text-white">ME</span>}
                </div>

                <div className={`flex flex-col max-w-[80%] ${msg.sender === 'user' ? 'items-end' : 'items-start'}`}>
                  <div className={`p-4 rounded-2xl ${msg.sender === 'ai'
                      ? 'bg-zinc-800 text-zinc-100 rounded-tl-none'
                      : 'bg-indigo-600 text-white rounded-tr-none'
                    }`}>
                    <p className="leading-relaxed text-sm md:text-base whitespace-pre-wrap">{msg.text}</p>
                  </div>
                  <span className="text-[10px] text-zinc-600 mt-2 px-1">
                    {msg.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </span>
                </div>
              </motion.div>
            ))}

            {isLoading && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="flex gap-4"
              >
                <div className="w-10 h-10 rounded-full bg-indigo-600 flex items-center justify-center">
                  <Loader2 className="w-5 h-5 text-white animate-spin" />
                </div>
                <div className="p-4 bg-zinc-800 rounded-2xl rounded-tl-none">
                  <p className="text-zinc-400">Değerlendiriliyor...</p>
                </div>
              </motion.div>
            )}

            <div ref={bottomRef} />
          </div>
        </ScrollArea>

        {/* Input Area */}
        <div className="absolute bottom-0 left-0 right-0 p-4 bg-gradient-to-t from-[#09090b] via-[#09090b] to-transparent">
          <div className="max-w-3xl mx-auto relative flex gap-2 items-end bg-zinc-900 border border-zinc-800 rounded-xl p-2 focus-within:ring-2 focus-within:ring-indigo-500/50 transition-all shadow-xl">
            <Button
              size="icon"
              variant="ghost"
              className={`text-zinc-400 hover:text-white hover:bg-zinc-800 ${isRecording ? 'text-red-500 animate-pulse' : ''}`}
              onClick={() => setIsRecording(!isRecording)}
            >
              <Mic className="w-5 h-5" />
            </Button>

            <Textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Cevabınızı buraya yazın..."
              className="min-h-[50px] max-h-[150px] border-0 focus-visible:ring-0 resize-none bg-transparent text-white p-3"
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  handleSend();
                }
              }}
              disabled={isLoading}
            />

            <Button
              size="icon"
              className="bg-indigo-600 hover:bg-indigo-700 text-white mb-1"
              onClick={handleSend}
              disabled={!input.trim() || isLoading}
            >
              <Send className="w-4 h-4" />
            </Button>
          </div>
          <p className="text-center text-xs text-zinc-600 mt-2">MockMatch AI, RAG teknolojisi ile cevaplarınızı dokümantasyondan kontrol ediyor.</p>
        </div>
      </div>
    </div>
  );
};

const ReportCard = () => {
  const [report, setReport] = useState<ReportResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchReport = async () => {
      try {
        const data = await api.getReport();
        setReport(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Rapor alınamadı');
      } finally {
        setLoading(false);
      }
    };
    fetchReport();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Loader2 className="w-12 h-12 text-indigo-500 animate-spin" />
      </div>
    );
  }

  if (error || !report) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <AlertCircle className="w-12 h-12 text-red-500 mx-auto mb-4" />
          <p className="text-zinc-400">{error || 'Rapor yüklenemedi'}</p>
        </div>
      </div>
    );
  }

  const formatDuration = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="min-h-screen pt-20 pb-20 px-6 bg-[#09090b] text-white">
      <div className="max-w-5xl mx-auto space-y-8">

        {/* Summary Header */}
        <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
          <div>
            <h1 className="text-3xl font-bold flex items-center gap-3">
              Mülakat Raporu
              <Badge className="bg-yellow-500/20 text-yellow-500 hover:bg-yellow-500/30 border-yellow-500/50">{report.level_badge}</Badge>
            </h1>
            <p className="text-zinc-400 mt-2">{report.summary}</p>
          </div>
          <div className="flex items-center gap-4 bg-zinc-900 p-4 rounded-xl border border-zinc-800">
            <div className="text-center px-4 border-r border-zinc-800">
              <div className="text-xs text-zinc-500 uppercase">Skor</div>
              <div className="text-3xl font-bold text-indigo-400">{report.total_score}<span className="text-sm text-zinc-600">/100</span></div>
            </div>
            <div className="text-center px-2">
              <div className="text-xs text-zinc-500 uppercase">Süre</div>
              <div className="text-xl font-bold text-white">{formatDuration(report.duration_seconds)}</div>
            </div>
          </div>
        </div>

        {/* Charts & Stats */}
        <div className="grid md:grid-cols-3 gap-6">
          <Card className="bg-zinc-900/50 border-zinc-800 col-span-1">
            <CardHeader>
              <CardTitle className="text-white text-lg">Yetenek Radarı</CardTitle>
            </CardHeader>
            <CardContent className="h-[250px]">
              <ResponsiveContainer width="100%" height="100%">
                <RadarChart cx="50%" cy="50%" outerRadius="70%" data={report.skill_radar}>
                  <PolarGrid stroke="#3f3f46" />
                  <PolarAngleAxis dataKey="subject" tick={{ fill: '#a1a1aa', fontSize: 10 }} />
                  <PolarRadiusAxis angle={30} domain={[0, 100]} tick={false} axisLine={false} />
                  <Radar
                    name="Senin Skorun"
                    dataKey="A"
                    stroke="#818cf8"
                    strokeWidth={2}
                    fill="#818cf8"
                    fillOpacity={0.3}
                  />
                </RadarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

          <Card className="bg-zinc-900/50 border-zinc-800 col-span-2">
            <CardHeader>
              <CardTitle className="text-white text-lg">Detaylı Analiz</CardTitle>
              <CardDescription>Soru bazlı değerlendirme</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4 max-h-[300px] overflow-y-auto">
              {report.questions.map((q, i) => (
                <div key={i} className={`p-4 rounded-lg ${q.is_correct ? 'bg-green-500/5 border border-green-500/20' : 'bg-red-500/5 border border-red-500/20'}`}>
                  <div className="flex items-start gap-3">
                    {q.is_correct ? (
                      <CheckCircle2 className="w-5 h-5 text-green-500 mt-1 flex-shrink-0" />
                    ) : (
                      <AlertCircle className="w-5 h-5 text-red-500 mt-1 flex-shrink-0" />
                    )}
                    <div className="space-y-2 w-full">
                      <h4 className={`font-semibold text-sm ${q.is_correct ? 'text-green-400' : 'text-red-400'}`}>
                        Soru {i + 1}: {q.score}/10
                      </h4>
                      <p className="text-xs text-zinc-400 line-clamp-2">{q.question}</p>
                    </div>
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>
        </div>

        {/* Strengths & Improvements */}
        <div className="grid md:grid-cols-2 gap-6">
          {report.strengths.length > 0 && (
            <Card className="bg-zinc-900/50 border-zinc-800">
              <CardHeader>
                <CardTitle className="text-white text-lg flex items-center gap-2">
                  <CheckCircle2 className="w-5 h-5 text-green-500" />
                  Güçlü Yönler
                </CardTitle>
              </CardHeader>
              <CardContent>
                <ul className="space-y-2">
                  {report.strengths.map((s, i) => (
                    <li key={i} className="text-sm text-zinc-300 flex items-start gap-2">
                      <span className="text-green-500">•</span> {s}
                    </li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          )}

          {report.improvements.length > 0 && (
            <Card className="bg-zinc-900/50 border-zinc-800">
              <CardHeader>
                <CardTitle className="text-white text-lg flex items-center gap-2">
                  <BookOpen className="w-5 h-5 text-yellow-500" />
                  Gelişim Alanları
                </CardTitle>
              </CardHeader>
              <CardContent>
                <ul className="space-y-2">
                  {report.improvements.map((s, i) => (
                    <li key={i} className="text-sm text-zinc-300 flex items-start gap-2">
                      <span className="text-yellow-500">•</span> {s}
                    </li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          )}
        </div>

        <div className="flex justify-center gap-4 pt-8">
          <Button
            variant="outline"
            className="border-zinc-700"
            onClick={() => {
              api.clearSessions();
              window.location.reload();
            }}
          >
            Yeni Mülakat
          </Button>
          <Button className="bg-white text-black hover:bg-zinc-200 px-8">
            Raporu PDF Olarak İndir
          </Button>
        </div>

      </div>
    </div>
  );
};

// --- Main App ---

export default function App() {
  const [appState, setAppState] = useState<AppState>('onboarding');
  const [cvAnalysis, setCvAnalysis] = useState<CVAnalysisResponse | null>(null);
  const [firstQuestion, setFirstQuestion] = useState<string>('');

  const handleCVAnalyzed = (analysis: CVAnalysisResponse & { level?: string }) => {
    setCvAnalysis(analysis);
    setAppState('analyzing');
  };

  const handleInterviewReady = (question: string) => {
    setFirstQuestion(question);
    setAppState('interview');
  };

  return (
    <div className="min-h-screen bg-[#09090b] text-white font-sans selection:bg-indigo-500/30">
      <Header />

      <main>
        <AnimatePresence mode="wait">
          {appState === 'onboarding' && (
            <motion.div key="onboarding" exit={{ opacity: 0 }}>
              <OnboardingStep onStart={handleCVAnalyzed} />
            </motion.div>
          )}

          {appState === 'analyzing' && cvAnalysis && (
            <motion.div key="analyzing" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <AnalyzingStep
                onComplete={handleInterviewReady}
                level={(cvAnalysis as any).level || 'mid'}
              />
            </motion.div>
          )}

          {appState === 'interview' && (
            <motion.div key="interview" initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="h-full">
              <InterviewRoom
                firstQuestion={firstQuestion}
                onFinish={() => setAppState('report')}
              />
            </motion.div>
          )}

          {appState === 'report' && (
            <motion.div key="report" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
              <ReportCard />
            </motion.div>
          )}
        </AnimatePresence>
      </main>
    </div>
  );
}
