<?php
// search.php
require_once 'db.php';

$search = trim($_GET['query'] ?? '');
$results = [];

if (!empty($search)) {
    // استخدام استعلام مجهز مع الـ LIKE للبحث الجزئي
    $query_param = "%$search%";
    $stmt = $pdo->prepare("SELECT * FROM students WHERE name LIKE ? OR email LIKE ? OR major LIKE ? ORDER BY id DESC");
    $stmt->execute([$query_param, $query_param, $query_param]);
    $results = $stmt->fetchAll();
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Search Students</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="header">
        <h1>Search <span>Student Directory</span></h1>
    </div>
    <div class="container">
        <div class="top-bar">
            <a href="index.php" class="btn btn-secondary"><- Back to Dashboard</a>
        </div>

        <form action="search.php" method="GET" style="display: flex; gap: 10px; margin-bottom: 30px; align-items: center;">
            <input type="text" name="query" placeholder="Enter name, email or major..." value="<?php echo htmlspecialchars($search); ?>" required style="flex: 1;">
            <button type="submit" class="btn" style="height: 42px;">Search</button>
        </form>

        <?php if (!empty($search)): ?>
            <h3 style="margin-bottom: 15px; color: #ce93d8;">Search Results for: "<?php echo htmlspecialchars($search); ?>"</h3>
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
                    <?php if (!empty($results)): ?>
                        <?php foreach ($results as $student): ?>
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
                            <td colspan="5" style="text-align: center; color: #888;">No match found.</td>
                        </tr>
                    <?php endif; ?>
                </tbody>
            </table>
        <?php endif; ?>
    </div>
</body>
</html>