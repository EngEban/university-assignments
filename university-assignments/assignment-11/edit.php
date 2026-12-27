<?php
// edit.php
require_once 'db.php';

$id = isset($_GET['id']) ? (int)$_GET['id'] : 0;

// جلب بيانات الطالب الحالية للنموذج
$stmt = $pdo->prepare("SELECT * FROM students WHERE id = ?");
$stmt->execute([$id]);
$student = $stmt->fetch();

if (!$student) {
    set_flash_message('error', 'Student not found!');
    header('Location: index.php');
    exit;
}

$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $name = trim($_POST['name'] ?? '');
    $email = trim($_POST['email'] ?? '');
    $major = trim($_POST['major'] ?? '');

    if (empty($name) || empty($email) || empty($major)) {
        $error = 'All fields are required!';
    } else {
        // تحديث البيانات بأمان
        $update_stmt = $pdo->prepare("UPDATE students SET name = ?, email = ?, major = ? WHERE id = ?");
        if ($update_stmt->execute([$name, $email, $major, $id])) {
            set_flash_message('success', 'Student records updated!');
            header('Location: index.php');
            exit;
        } else {
            $error = 'Could not update records.';
        }
    }
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Edit Student</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="header">
        <h1>Edit Student <span>Records</span></h1>
    </div>
    <div class="container">
        <div class="top-bar">
            <a href="index.php" class="btn btn-secondary"><- Cancel</a>
        </div>

        <?php if (!empty($error)): ?>
            <div class="alert alert-error"><?php echo $error; ?></div>
        <?php endif; ?>

        <form action="edit.php?id=<?php echo $id; ?>" method="POST">
            <div class="form-group">
                <label>Full Name</label>
                <input type="text" name="name" value="<?php echo htmlspecialchars($student['name']); ?>" required>
            </div>
            <div class="form-group">
                <label>Email Address</label>
                <input type="email" name="email" value="<?php echo htmlspecialchars($student['email']); ?>" required>
            </div>
            <div class="form-group">
                <label>Major</label>
                <input type="text" name="major" value="<?php echo htmlspecialchars($student['major']); ?>" required>
            </div>
            <button type="submit" class="btn">Update Records</button>
        </form>
    </div>
</body>
</html>