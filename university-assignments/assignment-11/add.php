<?php
// add.php
require_once 'db.php';

$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $name = trim($_POST['name'] ?? '');
    $email = trim($_POST['email'] ?? '');
    $major = trim($_POST['major'] ?? '');

    // التحقق البسيط من البيانات
    if (empty($name) || empty($email) || empty($major)) {
        $error = 'All fields are required!';
    } elseif (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
        $error = 'Invalid email format!';
    } else {
        // إدخال البيانات بأمان باستخدام الاستعلامات المجهزة
        $stmt = $pdo->prepare("INSERT INTO students (name, email, major) VALUES (?, ?, ?)");
        if ($stmt->execute([$name, $email, $major])) {
            set_flash_message('success', 'Student added successfully!');
            header('Location: index.php');
            exit;
        } else {
            $error = 'Something went wrong. Try again.';
        }
    }
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Add Student</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="header">
        <h1>Add New <span>Student</span></h1>
    </div>
    <div class="container">
        <div class="top-bar">
            <a href="index.php" class="btn btn-secondary"><- Back to List</a>
        </div>

        <?php if (!empty($error)): ?>
            <div class="alert alert-error"><?php echo $error; ?></div>
        <?php endif; ?>

        <form action="add.php" method="POST">
            <div class="form-group">
                <label>Full Name</label>
                <input type="text" name="name" required value="<?php echo htmlspecialchars($name ?? ''); ?>">
            </div>
            <div class="form-group">
                <label>Email Address</label>
                <input type="email" name="email" required value="<?php echo htmlspecialchars($email ?? ''); ?>">
            </div>
            <div class="form-group">
                <label>Major</label>
                <input type="text" name="major" required value="<?php echo htmlspecialchars($major ?? ''); ?>">
            </div>
            <button type="submit" class="btn">Save Student</button>
        </form>
    </div>
</body>
</html>