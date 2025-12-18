/**
 * Task API service for backend communication.
 * Provides CRUD operations for tasks.
 */
import axios, { AxiosInstance } from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface Task {
  id: string;
  user_id: string;
  title: string;
  description?: string;
  status: 'pending' | 'completed';
  created_at: string;
  completed_at?: string;
  updated_at: string;
  // New fields
  priority?: 'high' | 'medium' | 'low';
  tags?: string[];
  due_date?: string;
  recurrence_frequency?: 'daily' | 'weekly' | 'monthly';
  recurrence_interval?: number;
  recurrence_end_date?: string;
  parent_task_id?: string;
}

export interface CreateTaskRequest {
  title: string;
  description?: string;
  priority?: 'high' | 'medium' | 'low';
  tags?: string[];
  due_date?: string;
  recurrence_frequency?: 'daily' | 'weekly' | 'monthly';
  recurrence_interval?: number;
  recurrence_end_date?: string;
}

export interface UpdateTaskRequest {
  title?: string;
  description?: string;
  priority?: 'high' | 'medium' | 'low';
  tags?: string[];
  due_date?: string;
  recurrence_frequency?: 'daily' | 'weekly' | 'monthly';
  recurrence_interval?: number;
  recurrence_end_date?: string;
}

class TaskService {
  private api: AxiosInstance;

  constructor() {
    this.api = axios.create({
      baseURL: `${API_BASE_URL}/api`,
      headers: {
        'Content-Type': 'application/json',
      },
    });
  }

  /**
   * Get all tasks with optional status filter.
   */
  async getTasks(status?: 'pending' | 'completed'): Promise<Task[]> {
    const params = status ? { status_filter: status } : {};
    const response = await this.api.get<Task[]>('/tasks', { params });
    return response.data;
  }

  /**
   * Get a specific task by ID.
   */
  async getTask(id: string): Promise<Task> {
    const response = await this.api.get<Task>(`/tasks/${id}`);
    return response.data;
  }

  /**
   * Create a new task.
   */
  async createTask(data: CreateTaskRequest): Promise<Task> {
    const response = await this.api.post<Task>('/tasks', data);
    return response.data;
  }

  /**
   * Update an existing task.
   */
  async updateTask(id: string, data: UpdateTaskRequest): Promise<Task> {
    const response = await this.api.patch<Task>(`/tasks/${id}`, data);
    return response.data;
  }

  /**
   * Mark a task as completed.
   */
  async completeTask(id: string): Promise<Task> {
    const response = await this.api.post<Task>(`/tasks/${id}/complete`);
    return response.data;
  }

  /**
   * Delete a task.
   */
  async deleteTask(id: string): Promise<void> {
    await this.api.delete(`/tasks/${id}`);
  }

  /**
   * Complete a recurring task and get next instance.
   */
  async completeRecurringTask(id: string): Promise<{ completed: Task; next: Task | null } | null> {
    try {
      const response = await this.api.post<{ completed: Task; next: Task | null }>(`/tasks/${id}/complete-recurring`);
      return response.data;
    } catch (error) {
      console.error('Failed to complete recurring task:', error);
      return null;
    }
  }
}

// Export singleton instance
export const taskService = new TaskService();
