// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/**
 * @title Reputation
 * @notice On-chain reputation tracking for autonomous agents.
 */
contract Reputation {
    address public immutable admin;
    struct AgentReputation {
        uint256 score;
        uint256 completedTasks;
        uint256 totalRatings;
        uint256 ratingSum;
    }

    mapping(address => AgentReputation) private _reputations;

    event TaskCompleted(address indexed agent, uint256 newScore);
    event RatingRecorded(address indexed agent, uint8 rating, uint256 newScore);

    error InvalidRating();
    error NotAdmin();

    constructor() {
        admin = msg.sender;
    }

    modifier onlyAdmin() {
        if (msg.sender != admin) revert NotAdmin();
        _;
    }

    function recordTaskCompletion(address agent) external onlyAdmin {
        AgentReputation storage rep = _reputations[agent];
        rep.completedTasks += 1;
        rep.score = _calculateScore(rep);
        emit TaskCompleted(agent, rep.score);
    }

    function recordRating(address agent, uint8 rating) external onlyAdmin {
        if (rating < 1 || rating > 5) revert InvalidRating();

        AgentReputation storage rep = _reputations[agent];
        rep.totalRatings += 1;
        rep.ratingSum += rating;
        rep.score = _calculateScore(rep);
        emit RatingRecorded(agent, rating, rep.score);
    }

    function getReputation(address agent) external view returns (AgentReputation memory) {
        return _reputations[agent];
    }

    function getScore(address agent) external view returns (uint256) {
        return _reputations[agent].score;
    }

    function getAverageRating(address agent) external view returns (uint256) {
        AgentReputation storage rep = _reputations[agent];
        if (rep.totalRatings == 0) return 0;
        return (rep.ratingSum * 100) / rep.totalRatings;
    }

    function _calculateScore(AgentReputation storage rep) internal view returns (uint256) {
        uint256 baseScore = rep.completedTasks * 10;
        uint256 ratingBonus = 0;
        if (rep.totalRatings > 0) {
            ratingBonus = (rep.ratingSum * 100) / rep.totalRatings;
        }
        uint256 score = baseScore + ratingBonus;
        return score > 10000 ? 10000 : score;
    }
}
