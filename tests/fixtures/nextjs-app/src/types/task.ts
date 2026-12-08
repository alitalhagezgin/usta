export type Task = {
  id: string;
  title: string;
  notes: string | null;
  done: boolean;
  dueDate: string | null;
  createdAt: string;
};
