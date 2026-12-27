
// تعريف العناصر الأساسية
const taskInput = document.getElementById('taskInput');
const addBtn = document.getElementById('addBtn');
const taskList = document.getElementById('taskList');
const emptyMessage = document.getElementById('emptyMessage');
const taskCount = document.getElementById('taskCount');

let count = 0;

// دالة إضافة مهمة جديدة
addBtn.onclick = function() {
    let taskText = taskInput.value;

    // التأكد أن الحقل ليس فارغاً
    if(taskText.trim() !== "") {
        
        // إخفاء رسالة القائمة الفارغة
        emptyMessage.style.display = "none";

        // إنشاء عنصر li جديد
        let li = document.createElement('li');
        li.textContent = taskText;

        // إضافة زر حذف صغير بجانب المهمة
        let deleteBtn = document.createElement('button');
        deleteBtn.textContent = "X";
        deleteBtn.style.color = "red";
        deleteBtn.style.background = "none";
        deleteBtn.style.border = "none";
        deleteBtn.style.cursor = "pointer";
        
        // حذف المهمة عند الضغط على X
        deleteBtn.onclick = function() {
            li.remove();
            count--;
            taskCount.textContent = count;
            
            // إذا رجعت القائمة فارغة تظهر الرسالة مجدداً
            if(count === 0) {
                emptyMessage.style.display = "block";
            }
        };

        li.appendChild(deleteBtn);
        taskList.appendChild(li);

        // زيادة العداد وتحديثه
        count++;
        taskCount.textContent = count;

        // تفريغ الحقل
        taskInput.value = "";
    }
};