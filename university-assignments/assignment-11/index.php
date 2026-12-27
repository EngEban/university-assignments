<?php
// index.php
require_once 'db.php';

// حساب الصفحات
$limit = 10;
$page = isset($_GET['page']) ? (int)$GET['page'] : 1;
if ($page < 1) $page = 1;
$offset = ($page - 1) * $limit;

// جلب العدد الكلي للطلاب
$total_stmt = $pdo->query("SELECT COUNT(*) FROM students");
$total_students = $total_stmt->fetchColumn();
$total_pages = ceil($total_students / $limit);

// جلب بيانات الطلاب المحددة للصفحة الحالية
$stmt = $pdo->prepare("SELECT * FROM students ORDER BY id DESC LIMIT :limit OFFSET :offset");
$stmt->bindValue(':limit', $limit, PDO::PARAM_INT);
$stmt->bindValue(':offset', $offset, PDO::PARAM_INT);
$stmt->execute();
$students = $stmt->fetchAll();
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Student Management System</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="header">
        <h1>Student <span>Management System</span></h1>
    </div>
    <div class="container">
        <?php display_flash_message(); ?>
        
        <div class="top-bar">
            <a href="add.php" class="btn">+ Add New Student</a>
            <a href="search.php" class="btn btn-secondary">Search System</a>
        </div>

        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Major</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
                <?php if (!empty($students)): ?>
                    <?php foreach ($students as $student): ?>
                        <tr>
                            <td><?php echo $student['id']; ?></td>
                            <td><?php echo htmlspecialchars($student['name']); ?></td>
                            <td><?php echo htmlspecialchars($student['email']); ?></td>
                            <td><?php echo htmlspecialchars($student['major']); ?></td>
                            <td class="actions">
                                <a href="edit.php?id=<?php echo $student['id']; ?>" class="edit">Edit</a>
                                <a href="delete.php?id=<?php echo $student['id']; ?>" class="delete">Delete</a>
                            </td>
                        </tr>
                    <?php endforeach; ?>
                <?php else: ?>
                    <tr>
                        <td colspan="5" style="text-align: center; color: #888;">No students found.</td>
                    </tr>
                <?php endif; ?>
            </tbody>
        </table>

        <?php if ($total_pages > 1): ?>
            <div class="pagination">
                <?php for ($i = 1; $i <= $total_pages; $i++): ?>
                    <a href="index.php?page=<?php echo $i; ?>" class="<?php echo ($page == $i) ? 'active' : ''; ?>">
                        <?php echo $i; ?>
                    </a>
                <?php endfor; ?>
            </div>
        <?php endif; ?>
    </div>
</body>
</html>