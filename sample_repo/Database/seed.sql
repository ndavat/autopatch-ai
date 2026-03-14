CREATE TABLE Users (
    UserID INT PRIMARY KEY,
    UserName NVARCHAR(100),
    Email NVARCHAR(100)
);

INSERT INTO Users (UserID, UserName, Email) VALUES (1, 'Admin', 'admin@example.com');
GO
