import React from 'react';
import Layout from '@theme/Layout';
import Link from '@docusaurus/Link';

export default function Home() {
  return (
    <Layout
      title="Physical AI: The Definitive Guide"
      description="A deep dive into the future of Embodied Intelligence">
      
      {/* Dynamic Hero Section */}
      <header style={{
        padding: '120px 20px',
        background: 'linear-gradient(135deg, #0f172a 0%, #1e293b 100%)',
        color: 'white',
        minHeight: '90vh',
        display: 'flex',
        alignItems: 'center',
        position: 'relative',
        overflow: 'hidden'
      }}>
        {/* Glow Effects */}
        <div style={{ position: 'absolute', top: '10%', right: '10%', width: '300px', height: '300px', background: 'rgba(79, 172, 254, 0.15)', borderRadius: '50%', filter: 'blur(100px)' }}></div>
        
        <div style={{ 
          maxWidth: '1200px', 
          margin: '0 auto', 
          display: 'grid', 
          gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', 
          gap: '80px',
          alignItems: 'center',
          zIndex: 1 
        }}>
          
          {/* Left: Book Branding */}
          <div style={{ textAlign: 'left' }}>
            <span style={{
              backgroundColor: '#4facfe',
              color: '#000',
              padding: '6px 15px',
              borderRadius: '4px',
              fontSize: '0.9rem',
              fontWeight: '800',
              textTransform: 'uppercase'
            }}>New Publication</span>
            
            <h1 style={{ 
              fontSize: 'clamp(3rem, 6vw, 5rem)', 
              fontWeight: '900', 
              lineHeight: '1',
              margin: '25px 0',
              letterSpacing: '-1.5px'
            }}>
              Physical AI & <br />
              <span style={{ color: '#4facfe' }}>Humanoid Robotics</span>
            </h1>
            
            <p style={{ 
              fontSize: '1.4rem', 
              color: '#94a3b8', 
              marginBottom: '40px',
              lineHeight: '1.6',
              maxWidth: '550px'
            }}>
              The essential book on bridging the gap between digital brains and physical bodies. 
              Discover the principles of ROS 2, NVIDIA Isaac, and VLA.
            </p>
            
            <div style={{ display: 'flex', gap: '20px' }}>
              <Link 
                className="button" 
                to="/docs/ros2-nervous-system" 
                style={{ 
                  padding: '18px 50px', 
                  borderRadius: '8px', 
                  backgroundColor: '#4facfe',
                  color: '#000',
                  fontWeight: '900',
                  fontSize: '1.2rem',
                  border: 'none',
                  boxShadow: '0 10px 20px rgba(79, 172, 254, 0.3)'
                }}>
                Read Book Online
              </Link>
            </div>
          </div>

          {/* Right: The Book Mockup */}
          <div style={{ position: 'relative' }}>
            <div style={{
              width: '340px',
              height: '480px',
              background: 'linear-gradient(135deg, #1e293b 0%, #0f172a 100%)',
              margin: '0 auto',
              borderRadius: '4px 15px 15px 4px',
              boxShadow: '20px 30px 60px rgba(0,0,0,0.5)',
              border: '2px solid rgba(255,255,255,0.1)',
              display: 'flex',
              flexDirection: 'column',
              padding: '40px',
              position: 'relative'
            }}>
               <div style={{ borderLeft: '4px solid #4facfe', paddingLeft: '15px' }}>
                 <div style={{ fontSize: '0.8rem', color: '#4facfe', fontWeight: 'bold' }}>OFFICIAL GUIDE</div>
                 <div style={{ fontSize: '2.5rem', fontWeight: '900', color: '#fff', marginTop: '10px' }}>PHYSICAL<br/>AI</div>
               </div>
               <div style={{ marginTop: 'auto', borderTop: '1px solid rgba(255,255,255,0.1)', paddingTop: '20px' }}>
                 <p style={{ fontSize: '0.9rem', color: '#94a3b8', margin: 0 }}>AUTHOR</p>
                 <p style={{ fontSize: '1.1rem', fontWeight: 'bold', color: '#fff' }}>Qwen & Docusaurus</p>
               </div>
               {/* Book Spine Detail */}
               <div style={{ position: 'absolute', left: '10px', top: '0', bottom: '0', width: '2px', background: 'rgba(255,255,255,0.1)' }}></div>
            </div>
          </div>

        </div>
      </header>

      {/* Book Chapters Section */}
      <section style={{ padding: '100px 20px', backgroundColor: '#f8fafc' }}>
        <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
          <h2 style={{ textAlign: 'center', fontSize: '2.8rem', fontWeight: '900', color: '#0f172a', marginBottom: '60px' }}>Table of Contents</h2>
          
          <div style={{ 
            display: 'grid', 
            gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', 
            gap: '30px' 
          }}>
            {[
              { num: '01', title: 'The Robotic Nervous System', desc: 'Understanding ROS 2 nodes and communication.' },
              { num: '02', title: 'The Digital Twin', desc: 'Physics simulation using Gazebo and Unity.' },
              { num: '03', title: 'The AI-Robot Brain', desc: 'Perception and training with NVIDIA Isaac.' },
              { num: '04', title: 'Vision-Language-Action', desc: 'Integrating LLMs for humanoid intelligence.' }
            ].map((chapter) => (
              <div key={chapter.num} style={{ 
                padding: '40px', 
                backgroundColor: 'white', 
                borderRadius: '16px', 
                boxShadow: '0 4px 15px rgba(0,0,0,0.05)',
                border: '1px solid #e2e8f0'
              }}>
                <div style={{ fontSize: '2.5rem', fontWeight: '900', color: '#e2e8f0', marginBottom: '15px' }}>{chapter.num}</div>
                <h3 style={{ fontSize: '1.4rem', color: '#1e293b', marginBottom: '10px' }}>{chapter.title}</h3>
                <p style={{ color: '#64748b', fontSize: '1rem', lineHeight: '1.5' }}>{chapter.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>
    </Layout>
  );
}