import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "./ui/card";
import { Button } from "./ui/button";
import { Badge } from "./ui/badge";
import { Check, Circle, Flame, Plus, Calendar, TrendingUp } from "lucide-react";
import { useTranslation } from "../translations";

export function TodaysHabits({ user }) {
  const { t } = useTranslation();
  const [activities, setActivities] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [completedToday, setCompletedToday] = useState({});
  
  // Sample activities for HeveaTalent context
  const sampleActivities = [
    {
      id: 1,
      name: "Sangria Matinal",
      category: "Produção",
      currentStreak: 7,
      frequency: "daily",
      target: "Meta diária",
      description: "Realizar sangria das árvores no período matinal"
    },
    {
      id: 2,
      name: "Inspeção de Pragas",
      category: "Manutenção", 
      currentStreak: 3,
      frequency: "weekly",
      target: "Meta semanal",
      description: "Verificar presença de pragas e doenças"
    },
    {
      id: 3,
      name: "Medição de Produção",
      category: "Controle",
      currentStreak: 15,
      frequency: "daily", 
      target: "Meta diária",
      description: "Registrar volume de látex coletado"
    },
    {
      id: 4,
      name: "Limpeza de Talhão",
      category: "Manutenção",
      currentStreak: 0,
      frequency: "weekly",
      target: "Meta semanal", 
      description: "Manter área limpa e organizada"
    }
  ];

  useEffect(() => {
    // Simulate loading activities
    const loadActivities = () => {
      setIsLoading(true);
      setTimeout(() => {
        setActivities(sampleActivities);
        setIsLoading(false);
      }, 1000);
    };

    loadActivities();
  }, []);

  const handleToggleCompletion = (activityId) => {
    setCompletedToday(prev => ({
      ...prev,
      [activityId]: !prev[activityId]
    }));
  };

  const formatCompletionTime = () => {
    return new Date().toLocaleTimeString('pt-BR', {
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const today = new Date().toLocaleDateString('pt-BR', {
    weekday: 'long',
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  });

  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div className="h-7 bg-muted rounded animate-pulse w-48" />
            <div className="h-5 bg-muted rounded animate-pulse w-32" />
          </div>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {[...Array(4)].map((_, i) => (
              <div key={i} className="flex items-center justify-between p-4 border rounded-lg">
                <div className="flex items-center space-x-4">
                  <div className="w-10 h-10 rounded-full bg-muted animate-pulse" />
                  <div className="space-y-2">
                    <div className="h-5 bg-muted rounded animate-pulse w-48" />
                    <div className="h-4 bg-muted rounded animate-pulse w-32" />
                  </div>
                </div>
                <div className="text-right space-y-2">
                  <div className="h-4 bg-muted rounded animate-pulse w-20" />
                  <div className="h-3 bg-muted rounded animate-pulse w-16" />
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Calendar className="h-6 w-6 text-green-600" />
            <CardTitle className="text-xl">Atividades de hoje</CardTitle>
          </div>
          <span className="text-sm text-muted-foreground">
            {today}
          </span>
        </div>
        <CardDescription>
          Gerencie suas atividades diárias de heveicultura
        </CardDescription>
      </CardHeader>
      
      <CardContent>
        <div className="space-y-4">
          {activities.map((activity) => {
            const isCompleted = completedToday[activity.id];
            
            return (
              <div 
                key={activity.id} 
                className="flex items-center justify-between p-4 border rounded-lg hover:shadow-md transition-shadow"
              >
                <div className="flex items-center space-x-4">
                  <Button
                    variant="ghost"
                    size="icon"
                    className={`w-10 h-10 rounded-full ${
                      isCompleted
                        ? "bg-green-600 text-white"
                        : "border-2 border-muted-foreground text-muted-foreground hover:border-green-600 hover:text-green-600"
                    }`}
                    onClick={() => handleToggleCompletion(activity.id)}
                  >
                    {isCompleted ? (
                      <Check className="h-5 w-5" />
                    ) : (
                      <Circle className="h-3 w-3" />
                    )}
                  </Button>
                  
                  <div className="flex-1">
                    <h4 className="font-medium text-card-foreground">
                      {activity.name}
                    </h4>
                    <div className="flex items-center space-x-3 mt-1">
                      <Badge variant="outline" className="text-xs">
                        {activity.category}
                      </Badge>
                      <div className="flex items-center space-x-1">
                        <Flame className={`h-4 w-4 ${
                          activity.currentStreak > 0 ? "text-orange-500" : "text-muted-foreground"
                        }`} />
                        <span className={`text-sm ${
                          activity.currentStreak > 0 ? "font-medium text-orange-500" : "text-muted-foreground"
                        }`}>
                          {activity.currentStreak} {activity.currentStreak === 1 ? 'dia' : 'dias'}
                        </span>
                      </div>
                    </div>
                    <p className="text-xs text-muted-foreground mt-1">
                      {activity.description}
                    </p>
                  </div>
                </div>
                
                <div className="text-right">
                  <div className={`text-sm ${
                    isCompleted 
                      ? "text-green-600 font-medium" 
                      : "text-muted-foreground"
                  }`}>
                    {isCompleted ? "Concluído!" : "Pendente"}
                  </div>
                  <div className="text-xs text-muted-foreground">
                    {isCompleted 
                      ? formatCompletionTime()
                      : activity.target
                    }
                  </div>
                </div>
              </div>
            );
          })}

          {activities.length === 0 && (
            <div className="text-center py-8">
              <Calendar className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
              <p className="text-muted-foreground">
                Nenhuma atividade ainda. Crie sua primeira atividade de sangria!
              </p>
              <Button className="mt-4" size="sm">
                <Plus className="h-4 w-4 mr-2" />
                Adicionar Atividade
              </Button>
            </div>
          )}
          
          {activities.length > 0 && (
            <div className="mt-6 p-4 bg-muted/50 rounded-lg">
              <div className="flex items-center justify-between text-sm">
                <span className="font-medium">Progresso do dia:</span>
                <div className="flex items-center space-x-2">
                  <TrendingUp className="h-4 w-4 text-green-600" />
                  <span className="text-green-600 font-medium">
                    {Object.values(completedToday).filter(Boolean).length} de {activities.length} concluídas
                  </span>
                </div>
              </div>
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
}