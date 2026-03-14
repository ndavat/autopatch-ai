using Microsoft.AspNetCore.Mvc;

namespace Backend.Controllers
{
    [ApiController]
    [Route("[controller]")]
    public class UserController : ControllerBase
    {
        [HttpGet("search")]
        public IActionResult Search(string name)
        {
            // SONAR-BLOCKER-1: SQL Injection
            string query = "SELECT * FROM Users WHERE UserName = '" + name + "'";
            // Hardcoded secret (SONAR-BLOCKER-2)
            string apiKey = "AKIAIOSFODNN7EXAMPLE";
            return Ok("Searching...");
        }

        [HttpGet]
        public IActionResult Get()
        {
            try {
                // Some logic
                return Ok("User list");
            } catch {
                // SONAR-1: Avoid using a bare catch
                return StatusCode(500);
            }
        }
    }
}
