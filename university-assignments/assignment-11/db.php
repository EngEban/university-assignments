<?php
// db.php
if (session_status() === PHP_SESSION_NONE) {
    session_start();
}

$host = 'localhost';
$dbname = 'student_db';
$username = 'root';
$password = '';

try {
    // الاتصال باستخدام PDO مع تفعيل وضع الأخطاء
    $pdo = new PDO("mysql:host=$host;dbname=$dbname;charset=utf8", $username, $password);
    $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
    $pdo->setAttribute(PDO::ATTR_DEFAULT_FETCH_MODE, PDO::FETCH_ASSOC);
} catch (PDOException $e) {
    die("Database connection failed: " . $e->getMessage());
}

// دالة مساعدة لإنشاء رسائل التنبيه
function set_flash_message($type, $message) {
    $_SESSION['flash'] = ['type' => $type, 'message' => $message];
}

// دالة مساعدة لعرض رسائل التنبيه
function display_flash_message() {
    if (isset($_SESSION['flash'])) {
        $flash = $_SESSION['flash'];
        $class = ($flash['type'] === 'success') ? 'alert-success' : 'alert-error';
        echo "<div class='alert $class'>{$flash['message']}</div>";
        unset($_SESSION['flash']);
    }
}
?>