<?php
// delete.php
require_once 'db.php';

$id = isset($_GET['id']) ? (int)$_GET['id'] : 0;

// التأكد من وجود الطالب أولاً
$stmt = $pdo->prepare("SELECT name FROM students WHERE id = ?");
$stmt->execute([$id]);
$student = $stmt->fetch();

if (!$student) {
    set_flash_message('error', 'Student not found!');
    header('Location: index.php');
    exit;
}

// إذا ضغط المستخدم على تأكيد الحذف
if (isset($_POST['confirm'])) {
    $delete_stmt = $pdo->prepare("DELETE FROM students WHERE id = ?");
    $delete_stmt->execute([$id]);
    
    set_flash_message('success', 'Student deleted successfully!');
    header('Location: index.php');
    exit;
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Delete Student</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="header">
        <h1>Delete Student <span>Confirmation</span></h1>
    </div>
    <div class="container" style="text-align: center; margin-top: 50px;">
        <div style="background: rgba(255,255,255,0.02); padding: 40px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);">
            <h2 style="color: #f44336; margin-bottom: 15px;">Are you sure?</h2>
            <p style="margin-bottom: 25px; font-size: 1.1rem;">
                You are about to delete the record of student: <strong><?php echo htmlspecialchars($student['name']); ?></strong>.
            </p>
            <form action="delete.php?id=<?php echo $id; ?>" method="POST" style="background: none; border: none; padding: 0;">
                <button type="submit" name="confirm" class="btn btn-danger" style="margin-right: 10px;">Yes, Delete</button>
                <a href="index.php" class="btn btn-secondary">No, Cancel</a>
            </form>
        </div>
    </div>
</body>
</html>