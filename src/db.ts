import Dexie, { type Table } from 'dexie'

export type Priority = 'low' | 'medium' | 'high'
export type Difficulty = 'easy' | 'normal' | 'hard'
export type Task = { id?: number; title: string; date: string; time?: string; priority: Priority; difficulty: Difficulty; tag: string; completed: boolean; notes?: string; subtasks?: string[]; repeat?: 'none' | 'daily' | 'weekly' }
export type Note = { id?: number; title: string; body: string; folder: string; updatedAt: string; pinned?: boolean }
export type Folder = { id?: number; name: string; color: string }
export type Setting = { key: string; value: string }

export class MutetsDB extends Dexie {
  tasks!: Table<Task, number>
  notes!: Table<Note, number>
  folders!: Table<Folder, number>
  settings!: Table<Setting, string>
  constructor() {
    super('mutets-db')
    this.version(1).stores({ tasks: '++id, date, completed, priority, tag', notes: '++id, folder, updatedAt', folders: '++id, name', settings: 'key' })
  }
}

export const db = new MutetsDB()

const iso = (offset: number) => { const d = new Date(); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() + offset); return d.toISOString().slice(0, 10) }

export async function seedDatabase() {
  if (await db.tasks.count()) return
  await db.tasks.bulkAdd([
    { title: 'Подготовить презентацию проекта', date: iso(0), time: '10:00', priority: 'high', difficulty: 'hard', tag: 'Работа', completed: false, subtasks: ['Собрать идеи', 'Проверить слайды'], repeat: 'none' },
    { title: 'Забрать посылку', date: iso(0), time: '18:30', priority: 'medium', difficulty: 'easy', tag: 'Личное', completed: false, repeat: 'none' },
    { title: 'Утренняя прогулка', date: iso(0), time: '08:00', priority: 'low', difficulty: 'easy', tag: 'Здоровье', completed: true, repeat: 'daily' },
    { title: 'Позвонить команде', date: iso(1), time: '11:30', priority: 'medium', difficulty: 'normal', tag: 'Работа', completed: false, repeat: 'none' },
    { title: 'Разобрать входящие', date: iso(2), priority: 'low', difficulty: 'easy', tag: 'Работа', completed: false, repeat: 'none' },
    { title: 'Купить продукты', date: iso(3), priority: 'medium', difficulty: 'easy', tag: 'Дом', completed: false, repeat: 'none' },
    { title: 'Сходить в бассейн', date: iso(5), time: '19:00', priority: 'low', difficulty: 'normal', tag: 'Здоровье', completed: false, repeat: 'weekly' },
  ])
  await db.folders.bulkAdd([{ name: 'Все заметки', color: '#7768f5' }, { name: 'Работа', color: '#f3a75c' }, { name: 'Личное', color: '#71b7a4' }])
  await db.notes.bulkAdd([{ title: 'Идеи для недели', body: 'Сфокусироваться на главном и оставить пространство для отдыха.\n\n- Завершить презентацию\n- Найти время для прогулки', folder: 'Все заметки', updatedAt: new Date().toISOString(), pinned: true }, { title: 'Список покупок', body: 'Молоко\nОвощи\nКофе', folder: 'Личное', updatedAt: new Date().toISOString() }])
}
