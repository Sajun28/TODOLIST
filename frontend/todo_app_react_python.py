import React, { useState, useEffect, useMemo } from 'react';
import { Edit2, Trash2, Check, X, ChevronLeft, ChevronRight, Plus } from 'lucide-react';

// --- Utility Functions ---

// Function to determine if a task is 'Missed' (due time passed)
const isMissed = (task) => {
    if (task.completed) return false;
    // Check if the task time is in the past
    const now = new Date();
    const taskDateTime = new Date();
    
    // Parse task.time (e.g., "14:30")
    const [hours, minutes] = task.time.split(':').map(Number);
    taskDateTime.setHours(hours, minutes, 0, 0);

    return taskDateTime < now;
};

// Initial data for demonstration
const initialTasks = [
    { id: 1, time: '09:00', task: 'Review AWS IAM Concepts', completed: true, date: new Date().toISOString().split('T')[0] },
    { id: 2, time: '11:30', task: 'Design new feature roadmap', completed: false, date: new Date().toISOString().split('T')[0] },
    { id: 3, time: '14:30', task: 'Weekly team meeting', completed: false, date: new Date().toISOString().split('T')[0] },
    { id: 4, time: '17:00', task: 'Practice React state management', completed: false, date: new Date().toISOString().split('T')[0] },
];

const App = () => {
    const [tasks, setTasks] = useState(() => {
        try {
            const savedTasks = localStorage.getItem('react-todo-tasks');
            return savedTasks ? JSON.parse(savedTasks) : initialTasks;
        } catch (error) {
            console.error("Could not load tasks from localStorage:", error);
            return initialTasks;
        }
    });
    const [newTaskText, setNewTaskText] = useState('');
    const [newTaskTime, setNewTaskTime] = useState('09:00');
    const [editingTask, setEditingTask] = useState(null); // null or { id, time, task }
    const [currentTime, setCurrentTime] = useState(new Date());

    // Effect for saving tasks to localStorage whenever 'tasks' changes
    useEffect(() => {
        localStorage.setItem('react-todo-tasks', JSON.stringify(tasks));
    }, [tasks]);

    // Effect for updating time every minute
    useEffect(() => {
        const timerId = setInterval(() => {
            setCurrentTime(new Date());
        }, 60000); // Update every minute

        // Cleanup interval on component unmount
        return () => clearInterval(timerId);
    }, []);

    const todayDate = currentTime.toLocaleDateString('en-US', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' });
    const formattedTime = currentTime.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });

    // --- Task Manipulation Handlers ---

    const handleAddTask = (e) => {
        e.preventDefault();
        if (newTaskText.trim() === '') return;

        const newTask = {
            id: Date.now(),
            time: newTaskTime,
            task: newTaskText.trim(),
            completed: false,
            date: new Date().toISOString().split('T')[0]
        };
        setTasks([...tasks, newTask]);
        setNewTaskText('');
        setNewTaskTime('09:00');
    };

    const handleToggleComplete = (id) => {
        setTasks(tasks.map(task => 
            task.id === id ? { ...task, completed: !task.completed } : task
        ));
    };

    const handleDeleteTask = (id) => {
        setTasks(tasks.filter(task => task.id !== id));
    };

    const handleStartEdit = (task) => {
        setEditingTask({ ...task });
    };

    const handleSaveEdit = () => {
        if (!editingTask) return;
        setTasks(tasks.map(task => 
            task.id === editingTask.id ? { 
                ...task, 
                task: editingTask.task, 
                time: editingTask.time 
            } : task
        ));
        setEditingTask(null);
    };

    const handleChangeEdit = (e) => {
        setEditingTask({ ...editingTask, [e.target.name]: e.target.value });
    };

    // --- Analytics and Filtering ---

    const analysis = useMemo(() => {
        const completed = tasks.filter(task => task.completed);
        const missed = tasks.filter(task => isMissed(task));
        const yetToComplete = tasks.filter(task => !task.completed && !isMissed(task));
        
        return {
            completed,
            missed,
            yetToComplete,
            total: tasks.length
        };
    }, [tasks, currentTime]);

    const yetToCompleteTasks = analysis.yetToComplete;

    // --- UI Components ---

    const TaskItem = ({ task, index }) => {
        const missed = isMissed(task);
        const statusColor = task.completed ? 'text-green-600' : (missed ? 'text-red-600' : 'text-blue-600');
        const statusBg = task.completed ? 'bg-green-100' : (missed ? 'bg-red-100' : 'bg-blue-100');
        const lineThrough = task.completed ? 'line-through text-gray-400' : 'text-gray-800';

        if (editingTask && editingTask.id === task.id) {
            return (
                <li className="flex items-center p-3 mb-2 bg-yellow-50 rounded-lg shadow-sm">
                    <span className="w-8 font-semibold text-gray-500">{index + 1}.</span>
                    <input 
                        type="time" 
                        name="time"
                        value={editingTask.time} 
                        onChange={handleChangeEdit}
                        className="p-1 border border-yellow-300 rounded mr-2 w-24 text-sm"
                    />
                    <input
                        type="text"
                        name="task"
                        value={editingTask.task}
                        onChange={handleChangeEdit}
                        className="flex-grow p-1 border border-yellow-300 rounded text-sm"
                    />
                    <button 
                        onClick={handleSaveEdit} 
                        className="ml-4 p-2 bg-green-500 text-white rounded-full hover:bg-green-600 transition"
                        title="Save Changes"
                    >
                        <Check size={16} />
                    </button>
                    <button 
                        onClick={() => setEditingTask(null)} 
                        className="ml-2 p-2 bg-red-500 text-white rounded-full hover:bg-red-600 transition"
                        title="Cancel"
                    >
                        <X size={16} />
                    </button>
                </li>
            );
        }

        return (
            <li className={`flex items-center p-3 mb-2 rounded-lg shadow-sm border ${statusBg}`}>
                <span className="w-8 font-semibold text-gray-500">{index + 1}.</span>
                <span className={`w-16 font-medium ${statusColor} text-sm`}>{task.time}</span>
                <span className={`flex-grow truncate ${lineThrough} mr-4`}>{task.task}</span>
                
                <div className="flex space-x-2">
                    {/* Tick Box / Completion Toggle */}
                    <button 
                        onClick={() => handleToggleComplete(task.id)} 
                        className={`p-2 rounded-full transition ${task.completed ? 'bg-green-500 text-white hover:bg-green-600' : 'bg-white text-gray-500 border hover:bg-gray-100'}`}
                        title={task.completed ? "Mark as Incomplete" : "Mark as Complete"}
                    >
                        {task.completed ? <Check size={16} /> : <span className="w-4 h-4 block"></span>}
                    </button>
                    
                    {/* Edit Icon */}
                    <button 
                        onClick={() => handleStartEdit(task)} 
                        className="p-2 text-indigo-600 bg-white rounded-full hover:bg-indigo-100 transition"
                        title="Edit Task"
                    >
                        <Edit2 size={16} />
                    </button>
                    
                    {/* Delete Icon */}
                    <button 
                        onClick={() => handleDeleteTask(task.id)} 
                        className="p-2 text-red-600 bg-white rounded-full hover:bg-red-100 transition"
                        title="Delete Task"
                    >
                        <Trash2 size={16} />
                    </button>
                </div>
            </li>
        );
    };

    const StatCard = ({ color, count, label }) => (
        <div className={`p-4 rounded-xl shadow-lg border-b-4 ${
            color === 'green' ? 'bg-green-50 border-green-500' : 
            color === 'red' ? 'bg-red-50 border-red-500' : 
            'bg-blue-50 border-blue-500'
        } flex flex-col items-center justify-center`}>
            <div className={`text-4xl font-bold ${
                color === 'green' ? 'text-green-600' : 
                color === 'red' ? 'text-red-600' : 
                'text-blue-600'
            }`}>{count}</div>
            <p className="text-sm font-medium text-gray-600 mt-1">{label}</p>
        </div>
    );

    // --- Main Layout ---

    return (
        <div className="min-h-screen bg-gray-50 p-4 sm:p-8">
            <div className="max-w-4xl mx-auto">
                {/* --- Upper Part: Date, Time & Header --- */}
                <header className="mb-8 p-4 bg-white rounded-xl shadow-lg border-b-4 border-indigo-500">
                    <div className="flex justify-between items-center mb-2">
                        <h1 className="text-3xl font-bold text-indigo-700">Daily Task Tracker</h1>
                        <p className="text-lg font-semibold text-gray-700">{formattedTime}</p>
                    </div>
                    <p className="text-sm text-gray-500">{todayDate}</p>
                </header>

                {/* --- Add New Task Form --- */}
                <form onSubmit={handleAddTask} className="flex items-center space-x-3 mb-8 p-4 bg-white rounded-xl shadow-md">
                    <input
                        type="time"
                        value={newTaskTime}
                        onChange={(e) => setNewTaskTime(e.target.value)}
                        required
                        className="p-2 border border-gray-300 rounded-lg focus:ring-indigo-500 focus:border-indigo-500 w-24 text-sm"
                        title="Time"
                    />
                    <input
                        type="text"
                        placeholder="Enter new task description..."
                        value={newTaskText}
                        onChange={(e) => setNewTaskText(e.target.value)}
                        className="flex-grow p-2 border border-gray-300 rounded-lg focus:ring-indigo-500 focus:border-indigo-500"
                        required
                    />
                    <button
                        type="submit"
                        className="bg-indigo-600 hover:bg-indigo-700 text-white p-3 rounded-full shadow-lg transition duration-150"
                        title="Add Task"
                    >
                        <Plus size={20} />
                    </button>
                </form>

                {/* --- ToDo List (Yet to Complete) --- */}
                <h2 className="text-2xl font-semibold text-gray-800 mb-4 border-b pb-2">
                    Yet to Complete Tasks ({yetToCompleteTasks.length})
                </h2>
                <ul className="space-y-3 mb-10">
                    {yetToCompleteTasks.length > 0 ? (
                        yetToCompleteTasks.map((task, index) => (
                            <TaskItem key={task.id} task={task} index={index} />
                        ))
                    ) : (
                        <p className="text-gray-500 p-4 bg-white rounded-lg shadow-sm">
                            Hooray! No more pending tasks for now.
                        </p>
                    )}
                </ul>

                {/* --- Lower Part: Analytics and Scrollers --- */}
                <div className="p-6 bg-white rounded-xl shadow-2xl">
                    <h2 className="text-2xl font-bold text-indigo-700 mb-5">Task Analytics</h2>

                    {/* Stat Cards Row */}
                    <div className="grid grid-cols-3 gap-4 mb-8">
                        <StatCard color="green" count={analysis.completed.length} label="Completed" />
                        <StatCard color="red" count={analysis.missed.length} label="Missed/Incomplete" />
                        <StatCard color="blue" count={analysis.yetToComplete.length} label="Yet to Complete" />
                    </div>

                    {/* Scrollable Views */}
                    <div className="flex space-x-6 overflow-x-auto p-2 scrollbar-hide">
                        {/* Completed Tasks (Scroll Right) */}
                        <div className="flex-shrink-0 w-1/2 min-w-[300px] p-4 bg-green-50 border border-green-200 rounded-lg shadow-inner">
                            <h3 className="text-lg font-semibold text-green-700 mb-3 flex items-center">
                                <Check size={18} className="mr-2" /> Completed Tasks
                            </h3>
                            <div className="h-48 overflow-y-auto space-y-2">
                                {analysis.completed.length > 0 ? (
                                    analysis.completed.map(task => (
                                        <div key={task.id} className="p-2 bg-white rounded-md text-sm text-gray-700 flex justify-between">
                                            <span className="truncate">{task.task}</span>
                                            <span className="font-medium text-green-500">{task.time}</span>
                                        </div>
                                    ))
                                ) : (
                                    <p className="text-gray-500 text-sm">No completed tasks yet.</p>
                                )}
                            </div>
                            <div className="flex justify-end mt-2 text-sm text-green-600">
                                Scroll Right <ChevronRight size={16} className="ml-1" />
                            </div>
                        </div>

                        {/* Missed / Incomplete Tasks (Scroll Left) */}
                        <div className="flex-shrink-0 w-1/2 min-w-[300px] p-4 bg-red-50 border border-red-200 rounded-lg shadow-inner">
                            <h3 className="text-lg font-semibold text-red-700 mb-3 flex items-center">
                                <X size={18} className="mr-2" /> Missed / Incomplete
                            </h3>
                            <div className="h-48 overflow-y-auto space-y-2">
                                {analysis.missed.length > 0 || analysis.yetToComplete.length > 0 ? (
                                    [...analysis.missed, ...analysis.yetToComplete].map(task => (
                                        <div key={task.id} className="p-2 bg-white rounded-md text-sm text-gray-700 flex justify-between">
                                            <span className="truncate">{task.task}</span>
                                            <span className={`font-medium ${isMissed(task) ? 'text-red-500' : 'text-blue-500'}`}>{task.time}</span>
                                        </div>
                                    ))
                                ) : (
                                    <p className="text-gray-500 text-sm">Everything is up-to-date!</p>
                                )}
                            </div>
                            <div className="flex justify-start mt-2 text-sm text-red-600">
                                <ChevronLeft size={16} className="mr-1" /> Scroll Left
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default App;