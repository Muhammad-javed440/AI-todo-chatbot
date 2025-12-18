/**
 * Custom hook for task management.
 * Provides state management and API integration for tasks.
 */
'use client';

import { useState, useEffect, useCallback } from 'react';
import { taskService, Task, CreateTaskRequest, UpdateTaskRequest } from '../services/taskService';

export function useTasks(initialStatus?: 'pending' | 'completed') {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  /**
   * Fetch tasks from the API.
   */
  const fetchTasks = useCallback(async (status?: 'pending' | 'completed') => {
    try {
      setLoading(true);
      setError(null);
      const data = await taskService.getTasks(status);
      setTasks(data);
    } catch (err: any) {
      setError(err.message || 'Failed to fetch tasks');
      console.error('Error fetching tasks:', err);
    } finally {
      setLoading(false);
    }
  }, []);

  /**
   * Create a new task.
   */
  const createTask = useCallback(async (data: CreateTaskRequest): Promise<Task | null> => {
    try {
      setError(null);
      const newTask = await taskService.createTask(data);
      setTasks((prev) => [newTask, ...prev]);
      return newTask;
    } catch (err: any) {
      setError(err.message || 'Failed to create task');
      console.error('Error creating task:', err);
      return null;
    }
  }, []);

  /**
   * Update an existing task.
   */
  const updateTask = useCallback(async (id: string, data: UpdateTaskRequest): Promise<Task | null> => {
    try {
      setError(null);
      const updatedTask = await taskService.updateTask(id, data);
      setTasks((prev) =>
        prev.map((task) => (task.id === id ? updatedTask : task))
      );
      return updatedTask;
    } catch (err: any) {
      setError(err.message || 'Failed to update task');
      console.error('Error updating task:', err);
      return null;
    }
  }, []);

  /**
   * Complete a task.
   */
  const completeTask = useCallback(async (id: string): Promise<Task | null> => {
    try {
      setError(null);

      // Check if task is recurring
      const task = tasks.find(t => t.id === id);

      if (task?.recurrence_frequency) {
        // Use recurring endpoint
        const result = await taskService.completeRecurringTask(id);

        if (result) {
          // Update completed task and add next instance
          setTasks(prev => {
            const updated = prev.map(t => t.id === id ? result.completed : t);
            return result.next ? [...updated, result.next] : updated;
          });
          return result.completed;
        }
        return null;
      } else {
        // Regular completion
        const completedTask = await taskService.completeTask(id);
        setTasks((prev) =>
          prev.map((task) => (task.id === id ? completedTask : task))
        );
        return completedTask;
      }
    } catch (err: any) {
      setError(err.message || 'Failed to complete task');
      console.error('Error completing task:', err);
      return null;
    }
  }, [tasks]);

  /**
   * Delete a task.
   */
  const deleteTask = useCallback(async (id: string): Promise<boolean> => {
    try {
      setError(null);
      await taskService.deleteTask(id);
      setTasks((prev) => prev.filter((task) => task.id !== id));
      return true;
    } catch (err: any) {
      setError(err.message || 'Failed to delete task');
      console.error('Error deleting task:', err);
      return false;
    }
  }, []);

  /**
   * Refresh tasks.
   */
  const refresh = useCallback(() => {
    fetchTasks(initialStatus);
  }, [fetchTasks, initialStatus]);

  // Load tasks on mount
  useEffect(() => {
    fetchTasks(initialStatus);
  }, [fetchTasks, initialStatus]);

  return {
    tasks,
    loading,
    error,
    createTask,
    updateTask,
    completeTask,
    deleteTask,
    refresh,
  };
}
