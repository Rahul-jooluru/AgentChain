// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/**
 * @title Escrow
 * @notice Holds funds in escrow for agent-to-agent task payments.
 */
contract Escrow {
    enum TaskStatus { Created, Deposited, Completed, Released, Refunded, Cancelled }

    struct Task {
        address requester;
        address provider;
        uint256 amount;
        TaskStatus status;
        uint256 createdAt;
        uint256 completedAt;
    }

    mapping(uint256 => Task) public tasks;
    uint256 public taskCount;

    event TaskCreated(uint256 indexed taskId, address indexed requester, address indexed provider, uint256 amount);
    event FundsDeposited(uint256 indexed taskId, uint256 amount);
    event PaymentReleased(uint256 indexed taskId, address indexed provider, uint256 amount);
    event PaymentRefunded(uint256 indexed taskId, address indexed requester, uint256 amount);

    error InvalidTaskStatus();
    error InsufficientDeposit();
    error TransferFailed();

    function createTask(
        address provider,
        uint256 amount
    ) external returns (uint256 taskId) {
        taskId = ++taskCount;
        tasks[taskId] = Task({
            requester: msg.sender,
            provider: provider,
            amount: amount,
            status: TaskStatus.Created,
            createdAt: block.timestamp,
            completedAt: 0
        });
        emit TaskCreated(taskId, msg.sender, provider, amount);
    }

    function deposit(uint256 taskId) external payable {
        Task storage task = tasks[taskId];
        if (task.status != TaskStatus.Created) revert InvalidTaskStatus();
        if (msg.sender != task.requester) revert InvalidTaskStatus();
        if (msg.value < task.amount) revert InsufficientDeposit();

        task.status = TaskStatus.Deposited;
        emit FundsDeposited(taskId, msg.value);
    }

    function markCompleted(uint256 taskId) external {
        Task storage task = tasks[taskId];
        if (task.status != TaskStatus.Deposited) revert InvalidTaskStatus();
        if (msg.sender != task.provider) revert InvalidTaskStatus();

        task.status = TaskStatus.Completed;
        task.completedAt = block.timestamp;
    }

    function releasePayment(uint256 taskId) external {
        Task storage task = tasks[taskId];
        if (task.status != TaskStatus.Completed) revert InvalidTaskStatus();
        if (msg.sender != task.requester) revert InvalidTaskStatus();

        task.status = TaskStatus.Released;
        (bool success, ) = task.provider.call{value: task.amount}("");
        if (!success) revert TransferFailed();

        emit PaymentReleased(taskId, task.provider, task.amount);
    }

    function refund(uint256 taskId) external {
        Task storage task = tasks[taskId];
        if (task.status != TaskStatus.Deposited) revert InvalidTaskStatus();
        if (msg.sender != task.requester) revert InvalidTaskStatus();

        task.status = TaskStatus.Refunded;
        (bool success, ) = task.requester.call{value: address(this).balance}("");
        if (!success) revert TransferFailed();

        emit PaymentRefunded(taskId, task.requester, task.amount);
    }

    function getTask(uint256 taskId) external view returns (Task memory) {
        return tasks[taskId];
    }
}
